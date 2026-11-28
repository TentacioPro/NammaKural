# Live call harness (OVD builds, Sarvam audio)

Runs an Open-Voice-Drafter build with real Sarvam speech-to-text (Saaras) and TTS (Bulbul), and traces every stage of each call:
- voice detector and end-of-turn decisions;
- the audio sent to speech-to-text, the transcript and the Sarvam latency;
- the orchestrator's slots, safety and seal state;
- TTS first-chunk timing, pace and audio length;
- browser playback, interruptions and mute.

It was built on 29 Nov 2026 to test build 4. The findings it produced are in `docs/audit/open-voice-drafter-build4-live-trace.md`.

## Files
| File | Purpose |
|---|---|
| `run_live.py` | Launcher. Loads `SARVAM_API_KEY` from `.env` into the process (never prints it), installs the Sarvam adapters, wraps the build's stages with tracing, and serves `/tester`, `/trace/{session}`, `/harness/pace` and `/harness/client` on port 8795 |
| `tester.html` | Call tester in the Theru look: a scenario picker, the call button, mute, interrupt by voice or button, speed sliders, the live petition slip and the trace panel |
| `analyze_trace.py` | Per-call readout: what was heard, what was decided, what was said, and timings and errors. Pass a session id to filter |
| `latency.py` | End-to-end waterfall (end of speech → speech-to-text → orchestrator → TTS → first audio; plus "you hear it" from browser events), stats per reply type and per call, and tool counts |
| `smoke_ws.py` | Synthetic check: Bulbul speaks a Tamil line, which is streamed into `/ws/voice` |
| `export_transcripts.py` | Writes a readable `transcripts.md` (caller / agent / slots / WAV file per turn) from the trace files |

## Run
```powershell
$env:OVD_BUILD_DIR = "C:\path\to\extracted\open-voice-drafter"   # extract the build zip outside the repo
$env:LIVE_OUT_DIR  = "C:\path\to\scratch\live"                    # private: audio + trace + db
python -I docs\build\live_harness\run_live.py
```
Open `http://127.0.0.1:8795/tester` in Chrome, and wear headphones for natural interruption. Afterwards run `python docs\build\live_harness\analyze_trace.py` and `latency.py` with the same `LIVE_OUT_DIR`.

## Harness changes (these are not build fixes; each is a build defect to fix)
- **L1:** Bulbul's stream is asked for `linear16`, because the build requests MP3 and plays it as PCM (static).
- **L2:** the reply the orchestrator synthesises internally, then discards, is skipped.
- **L18:** the speech-to-text buffer is capped at 28 s, because Sarvam's sync endpoint rejects anything over 30 s.
- **L12:** after a sealed case, a closing word ("நன்றி", "bye") gets a harness goodbye.
- **Pace:** adjustable live; the build's defaults are 0.75 for read-backs and 1.0 otherwise.

## Privacy
`LIVE_OUT_DIR` holds raw caller audio and transcripts. The owner keeps them as proof under `evidence/live-calls/<date>-<build>/`. `evidence/` and `docs/build/live_harness/live/` are gitignored; never commit or share them (invariant I4). `export_transcripts.py <dir>` writes a readable `transcripts.md` there.
