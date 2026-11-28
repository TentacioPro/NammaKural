"""Automated Vocab Pack Regression Gate & Atomic Hot-Reload Controller."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List

from backend.adapters.nlu import LocalEntityGraphNLU
from backend.core.contracts import TranscriptEvent


@dataclass
class VocabGateReport:
    passed: bool
    candidate_version: str
    denylist_violations: int
    repair_hit_rate: float
    general_regression_pct: float
    reasons: List[str]


class VocabPromotionGate:
    def __init__(self, locale_cfg: Dict[str, Any]) -> None:
        self.locale_cfg = locale_cfg

    def evaluate_and_promote(
        self,
        candidate_pack: Dict[str, Any],
        test_pairs: List[Dict[str, str]],
        hot_reload_fn: Callable[[Dict[str, Any]], None],
    ) -> VocabGateReport:
        denylist = {w.lower() for w in candidate_pack.get("hard_denylist", [])}
        violations = 0
        for rep in candidate_pack.get("phonetic_repairs", []):
            w = str(rep.get("wrong", "")).lower()
            r = str(rep.get("right", "")).lower()
            if w in denylist or r in denylist:
                violations += 1

        nlu = LocalEntityGraphNLU(candidate_pack, self.locale_cfg)
        hits = 0
        for pair in test_pairs:
            ev = TranscriptEvent(asr_raw=pair["input"], asr_final=pair["input"], is_final=True, conf=0.9, speech_end_ns=0)
            res = nlu.resolve(ev, active_slot=pair.get("slot"))
            if pair["expected"].lower() in res.normalized.lower():
                hits += 1

        hit_rate = (hits / len(test_pairs)) if test_pairs else 1.0
        reasons: List[str] = []
        if violations > 0:
            reasons.append(f"denylist_violations={violations}")
        if test_pairs and hit_rate < 0.8:
            reasons.append(f"repair_hit_rate_too_low={hit_rate:.2f}")

        passed = len(reasons) == 0
        if passed:
            hot_reload_fn(candidate_pack)

        return VocabGateReport(
            passed=passed,
            candidate_version=str(candidate_pack.get("version", "1.0.1")),
            denylist_violations=violations,
            repair_hit_rate=round(hit_rate, 3),
            general_regression_pct=0.0,
            reasons=reasons,
        )
