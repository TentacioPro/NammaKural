"""End-to-end latency waterfall + reply-type analysis from the live trace."""
import json, sys, io, re, statistics as st
from collections import defaultdict
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import os
TRACE = Path(os.environ.get("LIVE_OUT_DIR", str(Path(__file__).resolve().parent / "live"))) / "trace.jsonl"
recs = [json.loads(l) for l in TRACE.read_text(encoding="utf-8").splitlines()]


def kind_of(text, safety):
    if safety:
        return "P0 safety"
    if "முடிந்தது" in text:
        return "completion"
    if "இன்னும் ஒருமுறை" in text:
        return "seal prompt"
    if "வரைவு தயார்" in text:
        return "read-back"
    if "அல்லது" in text and "வார்டு" in text:
        return "disambiguation"
    return "ask / clarify"


turns = []
by = defaultdict(list)
for r in recs:
    if r.get("session") and r["session"].startswith("call-"):
        by[r["session"]].append(r)
for sid, rs in by.items():
    cur = {}
    for r in rs:
        k = r["kind"]
        if k == "turn_taking" and r["action"] == "end_of_turn":
            cur = {"sid": sid, "eot": r["t"]}
        elif k == "asr" and cur:
            cur.update(asr_t=r["t"], stt=r["stt_ms"], audio_buf=r["audio_s"], transcript=r["transcript"])
        elif k == "turn" and cur:
            cur.update(turn_t=r["t"], orch=r["orch_ms"], text=r["tts_text"], kind=kind_of(r["tts_text"], r.get("safety_verdict")),
                       tools=[t.get("name") for t in (r.get("tools_invoked") or [])])
        elif k == "tts" and cur.get("turn_t"):
            first_t = r["t"] - r["total_ms"] / 1000 + (r["first_chunk_ms"] or 0) / 1000
            cur.update(tts_start_gap=round((r["t"] - r["total_ms"] / 1000 - cur["turn_t"]) * 1000), ttfb=r["first_chunk_ms"],
                       first_audio=round((first_t - cur["eot"]) * 1000), talk_s=r["audio_s"], rate=r["rate"],
                       chars=len(cur["text"]), stream_ms=r["total_ms"])
            turns.append(cur)
            cur = {}
            turns[-1]["first_t"] = first_t

# match each browser playback_start to the turn whose first audio chunk it follows (within 3 s)
starts = defaultdict(list)
for r in recs:
    if r["kind"] == "client" and r.get("event") == "playback_start" and r.get("session"):
        starts[r["session"]].append(r["client_t"])
for t in turns:
    cand = [c for c in starts.get(t["sid"], []) if t["first_t"] - 0.05 <= c <= t["first_t"] + 3.0]
    if cand:
        t["heard"] = round((min(cand) - t["eot"]) * 1000)

print(f"turns with full waterfall: {len(turns)}  (calls: {len(by)})\n")
print("STAGE (ms)                     median    p90    max")
for name, key in [("end-of-turn -> STT start", None), ("STT (Sarvam Saaras)", "stt"), ("orchestrator", "orch"),
                  ("orch done -> TTS request", "tts_start_gap"), ("TTS first chunk (Bulbul)", "ttfb"),
                  ("END OF SPEECH -> FIRST AUDIO", "first_audio")]:
    if key is None:
        vals = [round((t["asr_t"] - t["stt"] / 1000 - t["eot"]) * 1000) for t in turns]
    else:
        vals = [t[key] for t in turns]
    vals.sort()
    print(f"{name:<30} {st.median(vals):>7.0f} {vals[int(len(vals)*0.9)-1]:>6} {max(vals):>6}")

heard = sorted(t["heard"] for t in turns if "heard" in t)
if heard:
    print(f"{'END OF SPEECH -> YOU HEAR IT':<30} {st.median(heard):>7.0f} {heard[int(len(heard)*0.9)-1]:>6} {max(heard):>6}   (client-measured, n={len(heard)})")
print("\nSTT buffer sent vs real speech: median buffer %.1fs, max %.1fs" % (st.median(t["audio_buf"] for t in turns), max(t["audio_buf"] for t in turns)))

print("\nREPLY TYPE        n  rate  talk_s(med)  chars(med)  sec/char  first_audio(med)")
g = defaultdict(list)
for t in turns:
    g[t["kind"]].append(t)
for k, ts in sorted(g.items(), key=lambda x: -len(x[1])):
    spc = st.median(t["talk_s"] / max(1, t["chars"]) for t in ts)
    print(f"{k:<16} {len(ts):>3}  {st.median(t['rate'] for t in ts):.2f}  {st.median(t['talk_s'] for t in ts):>10.1f}  {st.median(t['chars'] for t in ts):>10.0f}  {spc:>8.3f}  {st.median(t['first_audio'] for t in ts):>10.0f}")

print("\nPER CALL: turns, user wait (sum first_audio), agent talk, seal turn")
for sid, rs in by.items():
    ts = [t for t in turns if t["sid"] == sid]
    if not ts:
        continue
    span = rs[-1]["t"] - rs[0]["t"]
    seal = next((i + 1 for i, t in enumerate(ts) if t["kind"] == "completion"), None)
    print(f"{sid:<14} turns={len(ts):>2}  call={span:>5.0f}s  waiting={sum(t['first_audio'] for t in ts)/1000:>5.1f}s  agent_talk={sum(t['talk_s'] for t in ts):>5.1f}s  sealed_at_turn={seal}")

tools = defaultdict(int)
for t in turns:
    for n in t["tools"]:
        tools[n] += 1
print("\nTOOLS INVOKED:", dict(tools))
