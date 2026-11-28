"""Live test launcher for OVD build 4 with Sarvam ASR/TTS and full-stage tracing.

Scratch-only. Reads SARVAM_API_KEY from D:/NammaKural/.env into the process env (never printed).
Writes one JSON line per event to TRACE; saves each finalized utterance WAV to AUDIO_DIR (local only).
"""
import json, os, sys, time, wave, functools, traceback
from dataclasses import asdict, is_dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("LIVE_OUT_DIR", str(HERE / "live")))  # gitignored; holds private audio
TRACE = OUT / "trace.jsonl"
AUDIO_DIR = OUT / "audio"
BUILD = Path(os.environ.get("OVD_BUILD_DIR", str(HERE / "run4" / "open-voice-drafter")))
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

for line in Path(os.environ.get("NK_ENV_FILE", "D:/NammaKural/.env")).read_text(encoding="utf-8").splitlines():
    if line.startswith("SARVAM_API_KEY="):
        os.environ["SARVAM_API_KEY"] = line.split("=", 1)[1].strip().strip('"')
os.environ.pop("OTEL_EXPORTER_OTLP_ENDPOINT", None)

sys.path.insert(0, str(BUILD))
os.chdir(BUILD)

from backend.api.app import create_app  # noqa: E402
from backend.adapters.providers.sarvam import SarvamSaarasStreamingASR, SarvamBulbulStreamingTTS, pcm16_to_wav_bytes  # noqa: E402

CTX = {"session": None, "utt": 0}
GOODBYE = "சரி, நன்றி. உங்கள் புகார் தயாரா இருக்கு. வணக்கம்."


def log(kind, **kw):
    rec = {"t": round(time.time(), 3), "kind": kind, "session": CTX["session"], **kw}
    with TRACE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")


app = create_app(db_path=str(OUT / "live.db"))
rt = app.state.runtime
orch = rt["orchestrator"]
asr = SarvamSaarasStreamingASR()
tts = SarvamBulbulStreamingTTS()
orch.asr, orch.tts = asr, tts
log("boot", asr="sarvam_saaras", tts=f"sarvam {tts.model} {tts.speaker}", key_present=bool(asr.api_key),
    llm=type(orch.llm).__name__, channel=rt.get("providers_cfg", {}).get("active_channel"))

# --- ASR: capture audio, Sarvam latency, raw payload, swallowed errors
_orig_twb = asr.transcribe_wav_bytes


def traced_twb(wav_bytes, epoch=1, speech_end_ns=None):
    CTX["utt"] += 1
    n = CTX["utt"]
    fn = AUDIO_DIR / f"{CTX['session']}_{n:03d}.wav"
    fn.write_bytes(wav_bytes)
    dur = (len(wav_bytes) - 44) / 32000.0
    t0 = time.perf_counter()
    try:
        ev = _orig_twb(wav_bytes, epoch=epoch, speech_end_ns=speech_end_ns)
        log("asr", n=n, audio_s=round(dur, 2), stt_ms=round((time.perf_counter() - t0) * 1000), transcript=ev.asr_final,
            conf=ev.conf, narrowband=ev.narrowband, keyterms=asr.active_keyterms[:25], wav=fn.name)
        return ev
    except Exception as exc:
        log("asr_error", n=n, audio_s=round(dur, 2), stt_ms=round((time.perf_counter() - t0) * 1000), error=repr(exc),
            body=getattr(getattr(exc, "response", None), "text", "")[:500], wav=fn.name)
        raise


asr.transcribe_wav_bytes = traced_twb

_orig_fin = asr.finalize


MAX_STT_BYTES = 28 * 32000  # Sarvam sync STT rejects >30 s; build 4 never trims (L3)


def traced_fin(epoch, speech_end_ns, hint_text=None):
    buf_s = len(asr._pcm_buf) / 32000.0
    if len(asr._pcm_buf) > MAX_STT_BYTES:
        log("harness_stt_trim", buffered_s=round(buf_s, 2), kept_s=28)
        del asr._pcm_buf[:len(asr._pcm_buf) - MAX_STT_BYTES]
    if not asr._pcm_buf:
        log("asr_empty_buffer", epoch=epoch)
    t0 = time.perf_counter()
    ev = _orig_fin(epoch, speech_end_ns, hint_text)
    log("asr_finalize", epoch=epoch, buffered_s=round(buf_s, 2), total_ms=round((time.perf_counter() - t0) * 1000),
        transcript=ev.asr_final, empty=not ev.asr_final)
    return ev


asr.finalize = traced_fin

# --- Orchestrator turn
_orig_pu = orch.process_utterance


async def traced_pu(session_id, transcript, *a, **kw):
    CTX["session"] = session_id
    t0 = time.perf_counter()
    CTX["in_turn"] = True
    try:
        res = await _orig_pu(session_id, transcript, *a, **kw)
    except Exception as exc:
        log("turn_error", input=transcript.asr_final, error=repr(exc), tb=traceback.format_exc()[-1500:])
        raise
    finally:
        CTX["in_turn"] = False
    # Harness-only goodbye (build 4 has no closing intent, L12): after a sealed case, closing words end the call.
    import re as _re
    if CTX.get("sealed_" + session_id) and _re.search(r"(nandri|bye|நன்றி|வணக்கம்|போதும்|thank)", transcript.asr_final or "", _re.I):
        res.tts_text = res.display_text = GOODBYE
        log("harness_goodbye", input=transcript.asr_final)
    if getattr(res, "case_status", None) in ("APPROVED", "CHANNEL_OPENED", "VERIFIED"):
        CTX["sealed_" + session_id] = True
    d = asdict(res) if is_dataclass(res) else dict(res.__dict__)
    keep = {k: d.get(k) for k in ("state", "case_status", "case_id", "confirmation_count", "draft_revision", "filled_slots",
                                  "missing_slots", "needs_disambiguation", "safety_verdict", "sentiment", "display_text",
                                  "tts_text", "speaking_rate", "stage_timings_ms", "tools_invoked", "active_agent_id",
                                  "redactions_applied", "dropped_stale", "transcript_provenance")}
    log("turn", input=transcript.asr_final, asr_conf=transcript.conf, orch_ms=round((time.perf_counter() - t0) * 1000), **keep)
    return res


orch.process_utterance = traced_pu

# --- TTS: first-chunk latency, total, errors
_orig_stream = tts.synthesize_stream


HARNESS_FIXES = {
    "tts_codec_linear16": "build requests output_audio_codec=mp3 but plays bytes as PCM16 -> static",
    "skip_inner_tts": "process_utterance synthesizes the whole reply (discarded) before the WS handler synthesizes it again",
}
log("harness_fixes", fixes=HARNESS_FIXES)

_orig_payload = tts.build_stream_payload


def pcm_payload(text, pace=None):
    p = _orig_payload(text, pace=pace)
    p["output_audio_codec"] = "linear16"
    return p


tts.build_stream_payload = pcm_payload


PACE = {"readback": 0.75, "normal": 1.0}  # build defaults: critical_readback_rate 0.75, normal 1.0
import dataclasses  # noqa: E402


async def traced_stream(plan, epoch, is_current, *a, **kw):
    if CTX.get("in_turn"):
        log("tts_inner_skipped", text=" | ".join(getattr(plan, "chunks", ()) or ())[:200])
        return
    build_rate = plan.speaking_rate or 1.0
    plan = dataclasses.replace(plan, speaking_rate=PACE["readback"] if build_rate < 0.9 else PACE["normal"])
    t0 = time.perf_counter()
    first, n, samples = None, 0, 0
    text = " | ".join(getattr(plan, "chunks", ()) or ())[:600]
    carry = b""
    try:
        async for ch in _orig_stream(plan, epoch, is_current, *a, **kw):
            data = carry + ch.pcm
            if len(data) % 2:
                carry, data = data[-1:], data[:-1]
            else:
                carry = b""
            if not data:
                continue
            ch = type(ch)(pcm=data, seq=ch.seq, epoch=ch.epoch, sample_rate_hz=ch.sample_rate_hz,
                          generated_monotonic_ns=ch.generated_monotonic_ns)
            n += 1
            samples += len(ch.pcm) // 2
            if first is None:
                first = round((time.perf_counter() - t0) * 1000)
                log("tts_first_chunk", ms=first)
            yield ch
        log("tts", text=text, rate=getattr(plan, "speaking_rate", None), first_chunk_ms=first,
            total_ms=round((time.perf_counter() - t0) * 1000), chunks=n, audio_s=round(samples / tts.speech_sample_rate, 2))
    except Exception as exc:
        log("tts_error", text=text, error=repr(exc), body=getattr(getattr(exc, "response", None), "text", "")[:500],
            after_chunks=n)
        raise


tts.synthesize_stream = traced_stream

# --- Turn-taking: VAD transitions, end-of-turn, barge-in
_orig_gc = orch.get_coordinator


@functools.wraps(_orig_gc)
def traced_gc(session_id):
    tc = _orig_gc(session_id)
    if not getattr(tc, "_traced", False):
        orig = tc.on_audio_activity
        state = {"last": None, "speech_since": None, "frames": 0, "max_p": 0.0}

        def on_act(speech_prob, *a, **kw):
            CTX["session"] = session_id
            ev = orig(speech_prob=speech_prob, *a, **kw)
            state["frames"] += 1
            state["max_p"] = max(state["max_p"], speech_prob)
            if ev.action not in (None, "none", "noop", "continue") or ev.state.value != state["last"]:
                log("turn_taking", action=ev.action, state=ev.state.value, epoch=ev.epoch, reason=getattr(ev, "reason", None),
                    p=speech_prob, frames_since_last=state["frames"], max_p=round(state["max_p"], 3))
                state["frames"], state["max_p"] = 0, 0.0
            state["last"] = ev.state.value
            return ev

        tc.on_audio_activity = on_act
        tc._traced = True
    return tc


orch.get_coordinator = traced_gc


# --- HTTP + WS traffic summary
@app.middleware("http")
async def http_trace(request, call_next):
    t0 = time.perf_counter()
    resp = await call_next(request)
    p = request.url.path
    if p.startswith("/v1/") and "telemetry/summary" not in p:
        log("http", method=request.method, path=p, status=resp.status_code, ms=round((time.perf_counter() - t0) * 1000))
    return resp


from fastapi.responses import HTMLResponse, JSONResponse  # noqa: E402


async def tester_page():
    return HTMLResponse((HERE / "tester.html").read_text(encoding="utf-8"))


async def trace_for(session_id: str, since: float = 0.0):
    out = []
    if TRACE.exists():
        for line in TRACE.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r.get("session") == session_id and r["t"] > since and not (r["kind"] == "turn_taking" and r.get("action") == "noop"):
                out.append(r)
    return JSONResponse(out)


async def pace_ctl(readback: float = None, normal: float = None):
    if readback is not None:
        PACE["readback"] = max(0.5, min(2.0, readback))
    if normal is not None:
        PACE["normal"] = max(0.5, min(2.0, normal))
    log("harness_pace", **PACE)
    return JSONResponse({**PACE, "goodbye": GOODBYE})


from fastapi import Request  # noqa: E402


async def client_event(request: Request):
    body = await request.json()
    CTX["session"] = body.pop("session", CTX["session"])
    log("client", **body)
    return JSONResponse({"ok": True})


app.add_api_route("/harness/pace", pace_ctl, methods=["GET"])
app.add_api_route("/harness/client", client_event, methods=["POST"])
app.add_api_route("/tester", tester_page, methods=["GET"])
app.add_api_route("/trace/{session_id}", trace_for, methods=["GET"])
# move our routes ahead of any SPA catch-all
app.router.routes[:] = [r for r in app.router.routes if getattr(r, "path", "") in ("/tester", "/trace/{session_id}", "/harness/pace", "/harness/client")] + \
    [r for r in app.router.routes if getattr(r, "path", "") not in ("/tester", "/trace/{session_id}", "/harness/pace", "/harness/client")]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8795, log_level="warning")
