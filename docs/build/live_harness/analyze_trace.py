"""Summarise live trace per session: ASR, turn-taking, conversation, TTS, latency, errors."""
import json, sys, io, re, statistics
from collections import defaultdict
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import os
TRACE = Path(os.environ.get("LIVE_OUT_DIR", str(Path(__file__).resolve().parent / "live"))) / "trace.jsonl"
only = sys.argv[1] if len(sys.argv) > 1 else None
LATIN = re.compile(r"[A-Za-z]{3,}(?:[ ,'./-]+[A-Za-z]{2,}){1,}")

by = defaultdict(list)
for line in TRACE.read_text(encoding="utf-8").splitlines():
    r = json.loads(line)
    by[r.get("session")].append(r)

e2e_all = []
for sid, recs in by.items():
    if sid is None or (only and only not in sid):
        continue
    print(f"\n=================== {sid}")
    eot_t = None
    pending_eot = None
    for r in recs:
        k = r["kind"]
        if k == "turn_taking":
            if r["action"] not in ("noop",):
                print(f"  [vad] {r['action']:<16} state={r['state']:<10} epoch={r['epoch']} reason={r.get('reason')} frames={r['frames_since_last']} max_p={r['max_p']}")
            if r["action"] == "end_of_turn":
                pending_eot = r["t"]
        elif k == "asr":
            print(f"  [asr] {r['audio_s']:>5}s audio  stt={r['stt_ms']}ms  conf={r['conf']}  nb={r['narrowband']}  -> {r['transcript']!r}  ({r['wav']})")
            if pending_eot is None:
                pending_eot = r["t"] - r["stt_ms"] / 1000
        elif k == "asr_error":
            print(f"  [ASR ERROR] {r['error']} {r.get('body','')}")
        elif k == "asr_empty_buffer":
            print("  [asr] finalize with EMPTY buffer")
        elif k == "turn":
            fs = r.get("filled_slots") or {}
            sv = r.get("safety_verdict")
            print(f"  [turn] in={r['input']!r}")
            print(f"         state={r['state']} case={r['case_status']} conf={r['confirmation_count']} rev={r['draft_revision']} disamb={r['needs_disambiguation']} orch={r['orch_ms']}ms")
            print(f"         slots: " + ", ".join(f"{a}={b}" for a, b in fs.items() if a != "issue_description"))
            if r.get("missing_slots"):
                print(f"         missing: {r['missing_slots']}")
            if sv:
                print(f"         SAFETY: {sv}")
            print(f"         stage_ms: {r.get('stage_timings_ms')}")
            print(f"         say: {r['tts_text']}")
            lat = LATIN.findall(r["tts_text"] or "")
            if lat:
                print(f"         !! English in speech: {lat}")
        elif k == "tts":
            e2e = round((r["t"] - r["total_ms"] / 1000 + r["first_chunk_ms"] / 1000 - pending_eot) * 1000) if pending_eot and r["first_chunk_ms"] else None
            if e2e:
                e2e_all.append(e2e)
            print(f"  [tts] first_chunk={r['first_chunk_ms']}ms total={r['total_ms']}ms audio={r['audio_s']}s rate={r['rate']}  speech_end->first_audio~{e2e}ms")
            pending_eot = None
        elif k == "tts_error":
            print(f"  [TTS ERROR] {r['error']} {r.get('body','')} text={r['text'][:120]}")
        elif k == "turn_error":
            print(f"  [TURN ERROR] {r['error']}\n{r['tb']}")
        elif k == "http":
            print(f"  [http] {r['method']} {r['path']} {r['status']} {r['ms']}ms")

if e2e_all:
    print(f"\nspeech_end->first_audio (server side): n={len(e2e_all)} median={statistics.median(e2e_all)}ms max={max(e2e_all)}ms")
