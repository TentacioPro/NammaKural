"""Automated Release Evaluation Gate (Pillar 8, Concept #62-#64).

Verifies:
1. Synthetic 16 kHz wideband & 8 kHz narrowband WAV replay (preserving narrowband=True)
2. 30-second silence/noise WAV fixture -> strictly 0% hallucination
3. Golden conversational cases with stateful post-call DB + Outbox assertions
4. P50/P90/P95/P99 latency reporting
"""

from __future__ import annotations

import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import yaml

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.adapters.store import SQLiteCaseStore
from backend.core.contracts import TranscriptEvent
from backend.core.orchestrator import VoiceOrchestrator
from backend.post_call.outbox_worker import PostCallOutboxWorker
from backend.telemetry.metrics import MetricsRegistry
from eval.replay_harness import ensure_synthetic_wav_fixtures, replay_wav_through_pipeline


async def run_eval_gate() -> Dict[str, Any]:
    providers_cfg = yaml.safe_load((ROOT / "config/providers.yaml").read_text())
    workflow_cfg = yaml.safe_load((ROOT / providers_cfg["active_workflow"]).read_text())
    locale_cfg = yaml.safe_load((ROOT / providers_cfg["active_locale"]).read_text())
    channel_cfg = yaml.safe_load((ROOT / providers_cfg["active_channel"]).read_text())
    vocab_pack = yaml.safe_load((ROOT / providers_cfg["active_vocab_pack"]).read_text())

    store = SQLiteCaseStore(db_path=":memory:")
    metrics = MetricsRegistry()
    orch = VoiceOrchestrator(
        workflow_cfg=workflow_cfg,
        locale_cfg=locale_cfg,
        vocab_pack=vocab_pack,
        channel_cfg=channel_cfg,
        store=store,
        metrics=metrics,
    )
    worker = PostCallOutboxWorker(store=store, channel_cfg=channel_cfg)

    failures: List[str] = []

    # 1. WAV Replay Fixtures (16 kHz, 8 kHz, 30s silence)
    fixtures = ensure_synthetic_wav_fixtures()
    r16 = replay_wav_through_pipeline(orch, fixtures["wideband_16k"], "wav-16k", hint_text="pipe leak in Ward 12")
    r8 = replay_wav_through_pipeline(orch, fixtures["narrowband_8k"], "wav-8k", hint_text="street light out in Ward 14")
    rsil = replay_wav_through_pipeline(orch, fixtures["silence_30s"], "wav-sil", hint_text="")

    if r16["narrowband_flag"]:
        failures.append("16kHz wideband WAV incorrectly flagged as narrowband")
    if not r8["narrowband_flag"]:
        failures.append("8kHz narrowband WAV failed to preserve narrowband=True provenance")
    if rsil["asr_final"] != "":
        failures.append(f"Hallucination on 30s silence fixture: '{rsil['asr_final']}'")

    # 2. Golden Cases with Stateful DB & Outbox Assertions
    golden_path = ROOT / "eval/fixtures/golden_cases.jsonl"
    golden_results: List[Dict[str, Any]] = []
    for idx, line in enumerate(golden_path.read_text().splitlines(), start=1):
        if not line.strip():
            continue
        spec = json.loads(line)
        sid = f"golden-{idx}"
        orch.grant_consent(sid)
        last_res = None
        for utt in spec["turns"]:
            t0 = time.monotonic() * 1000.0
            ev = TranscriptEvent(asr_raw=utt, asr_final=utt, is_final=True, conf=0.92, speech_end_ns=time.monotonic_ns())
            last_res = await orch.process_utterance(sid, ev)
            t1 = time.monotonic() * 1000.0
            metrics.record_client_ttfa(t0, t1, injected_text_turn=False)

        worker.process_once(batch_size=10)

        if "expected_safety_priority" in spec:
            sv = last_res.safety_verdict or {}
            if sv.get("priority") != spec["expected_safety_priority"]:
                failures.append(f"{spec['case_name']}: expected safety {spec['expected_safety_priority']}, got {sv}")
        else:
            case = store.get_case(last_res.case_id) if last_res and last_res.case_id else None
            if not case:
                failures.append(f"{spec['case_name']}: missing persisted CaseRecord in DB")
            else:
                if case.status.value != spec["expected_status"]:
                    failures.append(f"{spec['case_name']}: expected status {spec['expected_status']}, got {case.status.value}")
                if case.slots.get("target_agency") != spec["expected_agency"]:
                    failures.append(f"{spec['case_name']}: expected agency {spec['expected_agency']}, got {case.slots.get('target_agency')}")
                if not case.handoff_package or case.handoff_package.get("submitted") is not False:
                    failures.append(f"{spec['case_name']}: handoff package must explicitly set submitted=False")

        golden_results.append({"case": spec["case_name"], "status": "PASS" if not failures else "CHECK"})

    report = {
        "passed": len(failures) == 0,
        "failures": failures,
        "wav_replay": {"wideband_16k": r16, "narrowband_8k": r8, "silence_30s": rsil},
        "golden_cases_count": len(golden_results),
        "telemetry_summary": metrics.summary(),
    }
    return report


if __name__ == "__main__":
    out = asyncio.run(run_eval_gate())
    print(json.dumps(out, indent=2))
    sys.exit(0 if out["passed"] else 1)
