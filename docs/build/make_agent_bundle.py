"""Build handoff/nammakural-v4-agent-context.zip: everything the coding agent needs.

Usage (from D:\\NammaKural):  python docs/build/make_agent_bundle.py
Reuses the function-level extraction from assemble_context.py. Contains no secrets.
"""
from __future__ import annotations

import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assemble_context import KIMI_EXTRACT, KIMI_ZIP, NK, NK_EXTRACTS, extract  # noqa: E402

OUT = NK / "handoff" / "nammakural-v4-agent-context.zip"
BUNDLE = NK / "docs/build/bundle"

COPIES = {
    # authored for this bundle
    "README_FIRST.md": BUNDLE / "README_FIRST.md",
    "PROMPT.md": BUNDLE / "PROMPT.md",
    "PROMPT_ITERATION_4.md": BUNDLE / "PROMPT_ITERATION_4.md",
    "PROMPT_ITERATION_5.md": BUNDLE / "PROMPT_ITERATION_5.md",
    "PROMPT_ITERATION_6.md": BUNDLE / "PROMPT_ITERATION_6.md",
    "golden/routing_golden_cases.jsonl": BUNDLE / "routing_golden_cases.jsonl",
    "reference/PRODUCT_READINESS.md": NK / "docs/architecture/PRODUCT_READINESS_2026-11-29.md",
    "reference/research/tn-channels-by-district.md": NK / "docs/research/2026-11-29-tn-channels-by-district.md",
    "reference/research/tn-channels-draft.json": NK / "docs/research/2026-11-29-tn-channels-draft.json",
    "reference/research/tn-intent-to-fields.md": NK / "docs/research/2026-11-29-tn-intent-to-fields.md",
    "reference/research/tn-intent-routing-draft.json": NK / "docs/research/2026-11-29-tn-intent-routing-draft.json",
    "reference/research/tn-location-resolution.md": NK / "docs/research/2026-11-29-tn-location-resolution.md",
    "reference/research/voice-console-benchmark.md": NK / "docs/research/2026-11-29-voice-console-benchmark.md",
    "reference/studio_screen_api_map.md": NK / "docs/build/studio_screen_api_map.md",
    "AGENTS.md": BUNDLE / "AGENTS.md",
    "PRODUCT.md": BUNDLE / "PRODUCT.md",
    "design/DESIGN.md": BUNDLE / "DESIGN.md",
    "design/nammakural-revamp.html": NK / "frontend/mockups/nammakural-revamp.html",
    "concepts/CONCEPTS.acceptance.json": NK / "docs/build/CONCEPTS.json",
    "build/AGENT_BUILD_PROMPT.md": NK / "docs/build/AGENT_BUILD_PROMPT.md",
    "build/OVD_BUILD_PROMPT.md": NK / "docs/build/OVD_BUILD_PROMPT.md",
    # reference data and reviews
    "reference/nammakural/state_pack_tn.json": NK / "state_packs/tn.json",
    "reference/nammakural/golden_cases.jsonl": NK / "analytics/golden_cases.jsonl",
    "reference/nammakural/GAP_MAP.md": NK / "docs/architecture/END_TO_END_GRIEVANCE_FLOW_GAP_MAP.md",
    "reference/audits/voice-gap-assessment.html": NK / "docs/audit/voice-gap-assessment.html",
    "reference/audits/kimi-agent-stack-eval.md": NK / "docs/audit/kimi-agent-stack-eval.md",
    "reference/audits/open-voice-drafter-eval.md": NK / "docs/audit/open-voice-drafter-eval.md",
    "reference/audits/open-voice-drafter-build2-review.md": NK / "docs/audit/open-voice-drafter-build2-review.md",
    "reference/audits/open-voice-drafter-build3-review.md": NK / "docs/audit/open-voice-drafter-build3-review.md",
    "reference/audits/open-voice-drafter-build4-review.md": NK / "docs/audit/open-voice-drafter-build4-review.md",
    "reference/audits/open-voice-drafter-build4-live-trace.md": NK / "docs/audit/open-voice-drafter-build4-live-trace.md",
    "golden/live_golden_cases.jsonl": BUNDLE / "live_golden_cases.jsonl",
    "harness/README.md": NK / "docs/build/live_harness/README.md",
    "harness/run_live.py": NK / "docs/build/live_harness/run_live.py",
    "harness/tester.html": NK / "docs/build/live_harness/tester.html",
    "harness/analyze_trace.py": NK / "docs/build/live_harness/analyze_trace.py",
    "harness/latency.py": NK / "docs/build/live_harness/latency.py",
    "harness/export_transcripts.py": NK / "docs/build/live_harness/export_transcripts.py",
    "harness/smoke_ws.py": NK / "docs/build/live_harness/smoke_ws.py",
    "data/civic/tn_public_catalog.json": NK / "data/civic/tn_public_catalog.json",
    "data/civic/tn_esevai_service_index.json": NK / "data/civic/tn_esevai_service_index.json",
}


def main() -> None:
    manifest: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "nammakural-v4-agent-context"
        for dest, src in COPIES.items():
            out = root / dest
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, out)
            manifest.append(f"`{dest}` <- `{src.relative_to(NK) if src.is_relative_to(NK) else src}`")
        for name, (src, names) in NK_EXTRACTS.items():
            out = root / "reference/nammakural" / name
            out.write_text(extract((NK / src).read_text(encoding="utf-8"), names), encoding="utf-8")
            manifest.append(f"`reference/nammakural/{name}` <- `{src}`" + ("" if names is None else f" :: {', '.join(names)}"))
        with zipfile.ZipFile(KIMI_ZIP) as z:
            kimi_src = z.read(KIMI_EXTRACT[0]).decode("utf-8")
        out = root / "reference/kimi/tamil_numbers_dates.py"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(extract(kimi_src, KIMI_EXTRACT[1]), encoding="utf-8")
        manifest.append("`reference/kimi/tamil_numbers_dates.py` <- Kimi `backend/nlu.py` :: Tamil numbers and dates")
        (root / "MANIFEST.md").write_text("# Manifest\n\n" + "\n".join(f"- {m}" for m in sorted(manifest)) + "\n",
                                          encoding="utf-8")

        OUT.parent.mkdir(parents=True, exist_ok=True)
        if OUT.exists():
            OUT.unlink()
        with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(root.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(root.parent))
    print(f"{OUT}  ({OUT.stat().st_size // 1024} KB, {len(manifest) + 1} files)")


if __name__ == "__main__":
    main()
