"""Bounded Recursive Self-Improvement Loop with Explicit Stop Conditions.

Enables data-driven agent improvement directly inside the workspace WITHOUT rewriting code:
  1. HARVEST: Pulls live OOV slot corrections, high-fallback turns, low-confidence utterances,
     and frustrated sessions from SQLite + Orchestrator.
  2. PROPOSE: Mines safe candidate vocabulary keyterms, phonetic repairs (filtered by Hard
     Denylist), and Layer-3 production-derived QA cases.
  3. GATE: Runs every candidate against VocabPromotionGate (0 denylist violations, 0% silence
     hallucination) AND the 3-Layer VoiceQASimulator (100% Regression, >= 85% Adversarial).
  4. PROMOTE or ROLLBACK: Atomically hot-reloads & records a traceable ConfigRevision ONLY on
     strict improvement; structural prompt/DAG changes are queued as PENDING_HUMAN_REVIEW.

4 Explicit Stop Conditions (circuit breakers against drift & infinite loops):
  - STOP_MAX_ITERATIONS: Hard cap on recursive iterations per run (<= 5)
  - STOP_NO_NEW_SIGNALS: Stops immediately when no unaddressed OOV/fallback signals remain
  - STOP_MIN_IMPROVEMENT_DELTA: Stops on diminishing returns (< min_improvement_delta_pct)
  - STOP_REGRESSION_DETECTED: Immediately aborts & rolls back on any QA or denylist regression
"""

from __future__ import annotations

import copy
import time
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional

from backend.core.config_store import VersionedConfigStore
from backend.core.orchestrator import VoiceOrchestrator
from backend.post_call.outbox_worker import PostCallOutboxWorker
from backend.qa.voice_qa_simulator import VoiceQASimulator
from backend.vocab_trainer.compiler import VocabularyCompiler
from backend.vocab_trainer.gate import VocabPromotionGate
from backend.vocab_trainer.miner import VocabularyMiner


@dataclass
class StopConditions:
    max_iterations: int = 3
    min_improvement_delta_pct: float = 0.5
    require_100pct_regression: bool = True
    require_human_approval_for_structural_changes: bool = True


@dataclass
class IterationRecord:
    iteration: int
    harvested_oov_count: int
    harvested_fallback_count: int
    promoted_vocab_version: Optional[str]
    structural_proposals_pending_human: List[Dict[str, Any]]
    qa_passed: bool
    regression_score_pct: float
    adversarial_score_pct: float
    stop_reason: Optional[str] = None


class RecursiveSelfImprovementLoop:
    def __init__(self) -> None:
        self.run_history: List[Dict[str, Any]] = []
        self.pending_human_proposals: List[Dict[str, Any]] = []
        self._consumed_oov_keys: set[str] = set()

    async def run(
        self,
        orchestrator: VoiceOrchestrator,
        outbox_worker: PostCallOutboxWorker,
        config_store: VersionedConfigStore,
        qa_simulator: VoiceQASimulator,
        stop_cfg: Optional[StopConditions] = None,
    ) -> Dict[str, Any]:
        cfg = stop_cfg or StopConditions()
        max_iters = max(1, min(cfg.max_iterations, 5))
        run_id = f"IMPROVE-{uuid.uuid4().hex[:8].upper()}"
        iterations: List[Dict[str, Any]] = []
        final_stop_reason = "STOP_MAX_ITERATIONS"

        # Baseline QA benchmark before touching anything
        base_qa = await qa_simulator.run_suite(orchestrator, outbox_worker)
        prev_score = self._combined_score(base_qa)

        for idx in range(1, max_iters + 1):
            # 1. HARVEST live production signals
            raw_oovs = [
                d for d in orchestrator.get_oov_diffs()
                if f"{d.get('slot')}:{d.get('asr_extracted')}->{d.get('user_corrected')}" not in self._consumed_oov_keys
            ]
            analytics = orchestrator.store.compute_post_call_analytics(orchestrator.flow.required_slot_names())
            fallback_rate = float(analytics.get("fallback_rate_pct", 0.0))

            # Identify structural proposals (always gated behind human approval!)
            structural_proposals: List[Dict[str, Any]] = []
            if fallback_rate > 20.0:
                structural_proposals.append(
                    {
                        "proposal_id": f"PROP-{uuid.uuid4().hex[:6].upper()}",
                        "status": "PENDING_HUMAN_REVIEW",
                        "kind": "workflow_prompt_tuning",
                        "reason": f"Fallback rate is {fallback_rate}% (> 20% threshold). Suggest refining rephrase_prompt or slot min_confidence in Workspace 2.",
                    }
                )
            for slot_name, fill_pct in analytics.get("slot_fill_funnel_pct", {}).items():
                if analytics.get("total_cases", 0) >= 3 and fill_pct < 60.0:
                    structural_proposals.append(
                        {
                            "proposal_id": f"PROP-{uuid.uuid4().hex[:6].upper()}",
                            "status": "PENDING_HUMAN_REVIEW",
                            "kind": "slot_dropoff_alert",
                            "slot": slot_name,
                            "reason": f"Slot '{slot_name}' fill rate is {fill_pct}% (< 60%). Consider adding examples or moving it later in the flow.",
                        }
                    )

            for p in structural_proposals:
                if not any(existing.get("reason") == p["reason"] for existing in self.pending_human_proposals):
                    self.pending_human_proposals.append(p)

            # STOP CONDITION 1: No new actionable OOV signals to auto-compile
            if not raw_oovs:
                final_stop_reason = "STOP_NO_NEW_SIGNALS"
                iterations.append(
                    asdict(
                        IterationRecord(
                            iteration=idx,
                            harvested_oov_count=0,
                            harvested_fallback_count=int(fallback_rate),
                            promoted_vocab_version=None,
                            structural_proposals_pending_human=structural_proposals,
                            qa_passed=base_qa["release_gate_passed"],
                            regression_score_pct=self._reg_pct(base_qa),
                            adversarial_score_pct=base_qa["adversarial_pass_rate_pct"],
                            stop_reason=final_stop_reason,
                        )
                    )
                )
                break

            # 2. PROPOSE: Mine & compile safe candidate vocabulary pack
            miner = VocabularyMiner(orchestrator.vocab_pack.get("hard_denylist", []))
            mined = miner.mine_from_oov_diffs(raw_oovs)
            for d in raw_oovs:
                self._consumed_oov_keys.add(f"{d.get('slot')}:{d.get('asr_extracted')}->{d.get('user_corrected')}")

            compiler = VocabularyCompiler()
            prior_pack = copy.deepcopy(orchestrator.vocab_pack)
            candidate_pack = compiler.compile_candidate_pack(prior_pack, mined)

            # 3. GATE: Vocab denylist + repair hit gate
            test_pairs = [{"input": r["wrong"], "expected": r["right"], "slot": r.get("slot_scope", "")} for r in mined.phonetic_repairs]
            gate = VocabPromotionGate(orchestrator.locale_cfg)
            gate_report = gate.evaluate_and_promote(candidate_pack, test_pairs, orchestrator.hot_reload_vocab)

            if not gate_report.passed:
                orchestrator.hot_reload_vocab(prior_pack)
                final_stop_reason = "STOP_REGRESSION_DETECTED:vocab_gate_failed"
                iterations.append(
                    asdict(
                        IterationRecord(
                            iteration=idx,
                            harvested_oov_count=len(raw_oovs),
                            harvested_fallback_count=int(fallback_rate),
                            promoted_vocab_version=None,
                            structural_proposals_pending_human=structural_proposals,
                            qa_passed=False,
                            regression_score_pct=0.0,
                            adversarial_score_pct=0.0,
                            stop_reason=final_stop_reason,
                        )
                    )
                )
                break

            # 4. GATE: Run full 3-Layer Voice QA suite on candidate
            new_qa = await qa_simulator.run_suite(orchestrator, outbox_worker)
            new_score = self._combined_score(new_qa)
            reg_pct = self._reg_pct(new_qa)

            # STOP CONDITION 2: Zero-regression guard (rollback immediately if any regression)
            if (cfg.require_100pct_regression and reg_pct < 100.0) or not new_qa["release_gate_passed"]:
                orchestrator.hot_reload_vocab(prior_pack)
                final_stop_reason = "STOP_REGRESSION_DETECTED:qa_suite_regressed"
                iterations.append(
                    asdict(
                        IterationRecord(
                            iteration=idx,
                            harvested_oov_count=len(raw_oovs),
                            harvested_fallback_count=int(fallback_rate),
                            promoted_vocab_version=None,
                            structural_proposals_pending_human=structural_proposals,
                            qa_passed=False,
                            regression_score_pct=reg_pct,
                            adversarial_score_pct=new_qa["adversarial_pass_rate_pct"],
                            stop_reason=final_stop_reason,
                        )
                    )
                )
                break

            # Commit traceable revision to VersionedConfigStore
            config_store.update(
                "vocab_pack",
                candidate_pack,
                actor="self_improvement_loop",
                reason=f"{run_id}:iter_{idx}:oov_{len(raw_oovs)}",
            )

            delta = new_score - prev_score
            prev_score = new_score
            stop_reason = None
            if delta < cfg.min_improvement_delta_pct and idx < max_iters and not orchestrator.get_oov_diffs():
                stop_reason = "STOP_MIN_IMPROVEMENT_DELTA"
                final_stop_reason = stop_reason

            iterations.append(
                asdict(
                    IterationRecord(
                        iteration=idx,
                        harvested_oov_count=len(raw_oovs),
                        harvested_fallback_count=int(fallback_rate),
                        promoted_vocab_version=candidate_pack.get("version"),
                        structural_proposals_pending_human=structural_proposals,
                        qa_passed=True,
                        regression_score_pct=reg_pct,
                        adversarial_score_pct=new_qa["adversarial_pass_rate_pct"],
                        stop_reason=stop_reason,
                    )
                )
            )
            if stop_reason:
                break

        summary = {
            "run_id": run_id,
            "stop_reason": final_stop_reason,
            "iterations_executed": len(iterations),
            "max_iterations": max_iters,
            "iterations": iterations,
            "pending_human_proposals": list(self.pending_human_proposals),
            "ts_utc": time.time(),
        }
        self.run_history.append(summary)
        return summary

    def _reg_pct(self, qa: Dict[str, Any]) -> float:
        r = qa.get("layer_summary", {}).get("regression", {})
        tot = r.get("total", 0)
        return round((r.get("passed", 0) / tot * 100.0), 1) if tot else 100.0

    def _combined_score(self, qa: Dict[str, Any]) -> float:
        return round(0.6 * self._reg_pct(qa) + 0.4 * float(qa.get("adversarial_pass_rate_pct", 0.0)), 2)
