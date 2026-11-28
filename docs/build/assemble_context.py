"""Assemble the nammakural-v2 starting repo described in docs/build/OVD_BUILD_PROMPT.md.

Usage (from D:\\NammaKural):
    python docs/build/assemble_context.py [TARGET_DIR]

Default target: D:\\nammakural-v2. Extracts the Open-Voice-Drafter zip as the base, then adds
reference/ (only the named functions and constants from NammaKural and Kimi), data/, design/,
concepts/ and the build prompts. Never overwrites an existing target. Writes MANIFEST.md.
"""
from __future__ import annotations

import ast
import shutil
import sys
import zipfile
from pathlib import Path

NK = Path(__file__).resolve().parents[2]                      # D:\NammaKural
OVD_ZIP = Path(r"C:\Users\Abishek\Downloads\open-voice-drafter (1).zip")
KIMI_ZIP = Path(r"D:\GAMEZZZ\Kimi_Agent_Open-source Agent Stack.zip")
TARGET = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"D:\nammakural-v2")

# reference file -> (source file, top-level names to extract; None = whole file)
NK_EXTRACTS = {
    "sarvam_realtime.py": ("backend/sarvam_realtime.py", None),
    "stt_endpoint.py": ("backend/main.py", ["transcribe_audio_clip"]),
    "tts_service.py": ("backend/tts_service.py", None),
    "bilingual_reply.py": ("backend/agent_workflow.py",
                           ["split_tts_clauses", "_parse_bilingual_json", "speech_fields", "_tamil_prompt",
                            "_PUBLIC_STREETLIGHT", "_PROBLEM_DAYS", "_CORRECTION", "_RESUME_REQUEST", "_END_CALL"]),
    "nlu_patterns.py": ("backend/nlu.py",
                        ["_BACKCHANNEL_SET", "_INTERRUPT_RE", "_EMERGENCY_ROUTES", "life_safety_helpline",
                         "classify_semantic_vad", "_ISSUE_PATTERNS", "_ROAD_DEFECT", "_VICINITY", "_PLACE_WORD"]),
}
NK_COPIES = {
    "reference/nammakural/state_pack_tn.json": "state_packs/tn.json",
    "reference/nammakural/golden_cases.jsonl": "analytics/golden_cases.jsonl",
    "reference/nammakural/GAP_MAP.md": "docs/architecture/END_TO_END_GRIEVANCE_FLOW_GAP_MAP.md",
    "reference/audits/voice-gap-assessment.html": "docs/audit/voice-gap-assessment.html",
    "reference/audits/kimi-agent-stack-eval.md": "docs/audit/kimi-agent-stack-eval.md",
    "reference/audits/open-voice-drafter-eval.md": "docs/audit/open-voice-drafter-eval.md",
    "data/civic/tn_public_catalog.json": "data/civic/tn_public_catalog.json",
    "data/civic/tn_esevai_service_index.json": "data/civic/tn_esevai_service_index.json",
    "design/DESIGN.md": "DESIGN.md",
    "design/nammakural-demo.html": "frontend/mockups/nammakural-demo.html",
    "concepts/CONCEPTS.json": "docs/build/CONCEPTS.json",
    "AGENTS.md": "AGENTS.md",
    "build/AGENT_BUILD_PROMPT.md": "docs/build/AGENT_BUILD_PROMPT.md",
    "build/OVD_BUILD_PROMPT.md": "docs/build/OVD_BUILD_PROMPT.md",
}
KIMI_EXTRACT = ("nammakural-agent/backend/nlu.py",
                ["IST", "TAMIL_DIGITS", "_ORDINALS", "_RELATIVE_DAYS", "_PARTS_OF_DAY", "REPAIR_DENYLIST",
                 "parse_tamil_numbers", "parse_relative_date"])


def extract(source: str, names: list[str] | None) -> str:
    if names is None:
        return source
    tree = ast.parse(source)
    lines = source.splitlines()
    wanted, found = set(names), []
    for node in tree.body:
        targets: list[str] = []
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            targets = [node.name]
        elif isinstance(node, ast.Assign):
            targets = [t.id for t in node.targets if isinstance(t, ast.Name)]
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            targets = [node.target.id]
        if wanted & set(targets):
            start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
            found.append("\n".join(lines[start - 1:node.end_lineno]))
            wanted -= set(targets)
    if wanted:
        raise SystemExit(f"not found: {sorted(wanted)}")
    header = ("# READ-ONLY REFERENCE extracted from a prior build. Port the behavior; never import this file.\n"
              "# Imports and helpers it relied on are intentionally omitted.\n\n")
    return header + "\n\n\n".join(found) + "\n"


def main() -> None:
    if TARGET.exists():
        raise SystemExit(f"{TARGET} already exists; choose another path or remove it yourself.")
    # 1. Base: Open-Voice-Drafter
    with zipfile.ZipFile(OVD_ZIP) as z:
        z.extractall(TARGET.parent / "_ovd_tmp")
    shutil.move(str(TARGET.parent / "_ovd_tmp" / "open-voice-drafter"), str(TARGET))
    shutil.rmtree(TARGET.parent / "_ovd_tmp", ignore_errors=True)
    for junk in TARGET.rglob("__pycache__"):
        shutil.rmtree(junk, ignore_errors=True)

    written: list[str] = []
    # 2. NammaKural function-level references
    for name, (src, names) in NK_EXTRACTS.items():
        out = TARGET / "reference/nammakural" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(extract((NK / src).read_text(encoding="utf-8"), names), encoding="utf-8")
        written.append(f"{out.relative_to(TARGET)}  <-  {src}{'' if names is None else ' :: ' + ', '.join(names)}")
    # 3. Whole-file copies
    for dest, src in NK_COPIES.items():
        out = TARGET / dest
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(NK / src, out)
        written.append(f"{dest}  <-  {src}")
    # 4. Kimi Tamil numbers/dates
    with zipfile.ZipFile(KIMI_ZIP) as z:
        src_text = z.read(KIMI_EXTRACT[0]).decode("utf-8")
    out = TARGET / "reference/kimi/tamil_numbers_dates.py"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(extract(src_text, KIMI_EXTRACT[1]), encoding="utf-8")
    written.append(f"reference/kimi/tamil_numbers_dates.py  <-  Kimi {KIMI_EXTRACT[0]}")
    # 5. Placeholders the owner/agent must fill
    (TARGET / "PRODUCT.md").write_text(PRODUCT_STUB, encoding="utf-8")
    (TARGET / ".env.example").write_text("SARVAM_API_KEY=\n", encoding="utf-8")
    (TARGET / "MANIFEST.md").write_text("# Context manifest\n\n" + "\n".join(f"- `{w}`" for w in written) + "\n",
                                        encoding="utf-8")
    print(f"Assembled {TARGET} ({len(written)} context files). See MANIFEST.md.")


PRODUCT_STUB = """# PRODUCT

Goal: any Tamil Nadu resident reports a civic grievance by speaking Tamil/Tanglish; NammaKural
collects it in one call, then processes and submits it after the call so nobody navigates
government websites. All 38 districts.

The one journey: call -> consent -> describe issue + place -> confirm twice -> post-call routing,
submission via an allowed channel, receipt, SMS updates.

Non-goals: logging into portals, solving CAPTCHAs, relaying citizen OTPs (I1).

Locked quality thresholds (the agent may not relax these):
- P0 hazard recall: 100% on the hazard suite; hazard false-positive rate <= 1%.
- Confident wrong ward: <= 2.0%; abstention rate: <= 15% (M3 suite, all districts).
- Speech-end to first audio: median <= 1200 ms, P95 <= 2000 ms (browser); +300 ms on telephony.
- Sealed-draft rate on simulator personas: >= 90%.
"""

if __name__ == "__main__":
    main()
