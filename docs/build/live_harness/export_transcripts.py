"""Write a readable per-call transcript (with WAV references) from live trace files.

Usage: python export_transcripts.py <evidence_dir>
Reads every trace*.jsonl in the folder and writes <evidence_dir>/transcripts.md.
"""
import json, sys
from collections import defaultdict
from pathlib import Path

ev = Path(sys.argv[1])
calls = defaultdict(list)
for tf in sorted(ev.glob("trace*.jsonl")):
    for line in tf.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r.get("session"):
            calls[r["session"]].append(r)

out = ["# Live call transcripts", "", f"Source: {', '.join(p.name for p in sorted(ev.glob('trace*.jsonl')))}. "
       "Audio files are in `audio/`. Private owner recordings: never commit or share.", ""]
for sid, rs in sorted(calls.items(), key=lambda kv: kv[1][0]["t"]):
    rs.sort(key=lambda r: r["t"])
    out += [f"## {sid}", ""]
    for r in rs:
        k = r["kind"]
        if k == "asr":
            out.append(f"- **Caller** ({r['audio_s']} s sent, STT {r['stt_ms']} ms, `{r['wav']}`): {r['transcript'] or '_(empty)_'}")
        elif k == "asr_error":
            out.append(f"- **STT error** (`{r.get('wav')}`): {r['error']} {r.get('body', '')[:160]}")
        elif k == "turn":
            fs = r.get("filled_slots") or {}
            slots = ", ".join(f"{a}={b}" for a, b in fs.items() if a != "issue_description")
            sv = r.get("safety_verdict")
            out.append(f"- **Agent** [{r.get('case_status')}, seal {r.get('confirmation_count')}/2, rev {r.get('draft_revision')}]: {r.get('tts_text')}")
            if slots:
                out.append(f"  - slots: {slots}")
            if sv:
                out.append(f"  - safety: {sv}")
        elif k == "harness_goodbye":
            out.append("- _(harness goodbye sent)_")
        elif k == "client" and r.get("event") in ("barge_in_voice", "barge_in_button", "mute_on", "mute_off", "call_end"):
            out.append(f"- _client: {r['event']}_")
    out.append("")
(ev / "transcripts.md").write_text("\n".join(out), encoding="utf-8")
print(f"wrote {ev / 'transcripts.md'} ({len(calls)} sessions)")
