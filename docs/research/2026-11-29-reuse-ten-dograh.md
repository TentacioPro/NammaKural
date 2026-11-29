# What we can reuse from TEN VAD, TEN Turn Detection and Dograh (29 Nov 2026)

Read on 29 Nov 2026: each repo's README and LICENSE. Dograh's code (`main` at 28 Nov 2026) and TEN VAD's Python wrapper were read from shallow clones. Pipecat Smart Turn v3.2 was added for comparison, because Dograh uses it and it fills the gap TEN Turn Detection leaves.

## 1. Why we didn't start from these
Our first step was a requirements study: 65 concepts, later 79, written as *what the agent must do*. It named LiveKit and Silero, but it never asked *which open projects already do this, and what do we adopt?* The build prompts then asked the coding agent to implement each concept. So OVD hand-built:
- an energy-based speech detector;
- rule-based end of turn;
- YAML wait times;
- its own call review and test runner.

The live trace shows the cost:
- L17: no voice interruption;
- L39–L46: backchannels, read-back loops and two questions per turn;
- the 1.3 s median from end of speech to first audio.

Each of these is a solved problem in at least one of the projects below.

**Fix to the process:** every iteration prompt gets an "adopt before you build" table. It names the library or reference file to use for each concept, and building from scratch is allowed only with a reason. Section 5 is the first such table.

## 2. The three repos (and Smart Turn) in one table

| | TEN VAD | TEN Turn Detection | Smart Turn v3.2 (Pipecat) | Dograh |
|---|---|---|---|---|
| What | Frame-level speech detector, 10/16 ms hops at 16 kHz | Text classifier: `finished` / `unfinished` / `wait` | Audio end-of-turn classifier, up to 8 s of 16 kHz PCM | Whole voice-agent platform (Vapi/Retell alternative) on a Pipecat fork |
| Size, speed | Lib 0.3–0.7 MB; RTF 0.009–0.016 on desktop CPUs; WASM build | ~8B LLM (Qwen2.5-7B), BF16; GPU sample code; no latency published | ~8M params, 8 MB int8 ONNX; ~10–65 ms on CPU | Python API, Next.js UI, Postgres via Alembic, MinIO, coturn, docker compose |
| Languages | Acoustic; tested on English sets only | English and Chinese only | 23 languages incl. Hindi, Bengali, Marathi; **not Tamil** | Providers include Sarvam STT (`saarika:v2.5`, `saaras:v3`), TTS (`bulbul:v3`, `bulbul:v4-flash`) and LLM, `ta-IN` |
| Licence | Apache 2.0 **plus Agora conditions**: no deployment that competes with Agora or lets others compete; only for your own app and its direct end users | Same, **plus no hosting on end-user devices** | BSD-2-Clause; training code and data open | BSD-2-Clause, no extra terms |
| Verdict | **Adopt** (or Silero as fallback), after a Tamil check | **Reuse the idea, not the model** | **Adopt, then fine-tune on Tamil** | **Copy patterns and files** (BSD-2) |

**Licence note:** a civic service run for Tamil Nadu citizens fits "your own app and its direct end users". Offering NammaKural as a platform to other states or vendors may not. Get a review before the product phase (W9). Smart Turn and Dograh carry no such limit.

## 3. What each gives us, by concept

### TEN VAD → C11 (acoustic half), C22, C12, C9, C8
- **C11 / C22: speech detection and silence gating.** Replaces OVD's energy detector. TEN says it catches speech-to-silence changes faster than Silero, which lags by several hundred ms. That directly shortens our end-of-speech wait. Use one `TenVad(hop_size=256, threshold=0.5)` per stream, run off the event loop.
- **C12: false-interruption window.** Frame probabilities let us hold 250–350 ms before treating noise as a barge-in (call 9, noise without headphones: L44).
- **C8: client-side barge-in.** The WASM build can run in the tester page to stop playback the moment the caller speaks. Its licence has no end-user-device clause; Turn Detection's does.
- **C5:** it requires 16 kHz mono, which matches our resampling rule.
- **Must test:** the threshold on our 89 build 4 WAVs (Tamil, noisy, no headphones), compared against Silero, before switching.

### TEN Turn Detection → C11 (semantic half), C15, C13
- **Don't run the model.** It's 8B on a GPU, English and Chinese only, its system prompt isn't published, and it may not run on devices.
- **Reuse its label design.** Three classes: `finished`, `unfinished` (pause mid-thought), and `wait` (the caller tells the agent to stop). `wait` is exactly our C15 stop cue (`நிறுத்து`, "niruthunga", "stop"), which build 4 ignored eight times (L42).
- **Reuse its test-set format** (`finished.txt` / `unfinished.txt` / `wait.txt`). Build a Tamil and Tanglish version from our live transcripts (synthetic rewrites only, per I4) and make it a gate.

### Smart Turn v3.2 → C11, C9, C10
- Audio-based, 8 MB, CPU, BSD-2. It's what Dograh uses (`LocalSmartTurnAnalyzerV3`).
- Tamil isn't listed, but Hindi, Bengali and Marathi are, and training code plus data are open. **Plan:** run it as is against the Tamil turn set above; if `unfinished` recall is poor, fine-tune on our labelled Tamil clips (W7).
- Pair it with C9's per-slot waits: Smart Turn decides *whether* the turn is done, the slot type decides *how long* to wait for silence.

### Dograh → many concepts; files worth copying (BSD-2, keep the notice)
| Our concept | Dograh file | What to take |
|---|---|---|
| C11, C9 | `api/services/pipecat/run_pipeline.py` (turn strategies), `api/schemas/workflow_configurations.py` | Turn start and stop as **configurable strategies per agent**: `transcription` vs `turn_analyzer` stop (Smart Turn, `stop_secs` 2.0), speech timeout 5 s. Our YAML waits become studio settings (studio screen "Listening") |
| C12, C13 | same file: `MinWordsUserTurnStartStrategy` (default 2 words) | **A caller's turn starts only after 2 words**, so "ம்", "seri" and "aama" don't cut the agent off. Simplest fix for backchannel barge-ins |
| C16, C34 | `FunctionCallUserMuteStrategy`, `CallbackUserMuteStrategy` | Mute caller input while a blocking tool runs, gated by engine state |
| C17, greeting | `greeting.py`, `call_opening.py` (`OpeningInputGate`, Silero `stop_secs=0.2`) | Listen during the greeting without letting it trigger inference too early (our "call never started" L45) |
| C47, C46 | `spoken_tool_call_guard.py` | Strip JSON, markdown, identifiers and stage directions from **spoken** text only; text chat keeps them |
| C26, C32, C29 | `api/services/workflow/workflow_graph.py`, `builder_validation.py`, `node_specs/` | Nodes, edges, transitions and per-node tools as data with validation: our declarative flow graph |
| C66, C20 | `final_extraction.py` (60 s budget), `disposition_extraction.py`, `disposition_codes.py` | Post-call extraction as its own budgeted step after hang-up, **not inside the turn handler** (build 5's defect) |
| C62, C77 | `api/services/workflow/qa/` (per-node LLM review, metrics, Langfuse spans) | A post-call quality review per flow node: feeds our per-turn call review and failure reasons |
| C61, W7 | `evals/stt/benchmark.py`, `evals/visualizer/` | Streaming STT benchmark with key-term boosting: base for our WER runs (milestone K) |
| C74, C58 | `api/services/telephony/` (Asterisk ARI, Plivo, **Vobiz**, Twilio…), `call_transfer_manager.py` | Phone line and warm transfer to a human; Vobiz and Plivo are Indian carriers |
| C65, C78 | `services/call_concurrency/`, `quota_service.py` | Concurrency caps and quotas per organisation |
| C59, C60 | `pipeline_metrics_aggregator.py`, `tracing_config.py`, `turn_context.py` | One turn tracker per call; every LLM generation recorded inside its turn |

**Not in Dograh; still ours:** Tamil NLU and entities (C21–C25), the two-register split (C43–C46), consent, OTP and the double-confirm seal (C50–C56), honest case states (C55), civic routing, channels and mandates (C66–C70), status loop (C72), clustering (C73).

## 4. Coverage across the 79 concepts
| Group | Concepts | Help from these repos |
|---|---|---|
| Media & DSP (C1–C8) | 8 | C5, C8 (TEN VAD), C1–C2 (Dograh's coturn and transport setup) |
| Turn-taking (C9–C17) | 9 | **All nine**: the biggest win |
| ASR & Tamil NLU (C18–C25) | 8 | C19 (key-term benchmark), C20 (extraction), C22 (VAD gating); Tamil NLU itself: none |
| Flow (C26–C33) | 8 | C26, C29, C32 (workflow graph) |
| Tools (C34–C41) | 8 | C34, C35 (mute and tool strategies); epochs are already ours |
| Tamil speech & TTS (C42–C49) | 8 | C46, C47 (spoken-output guard); C48 via Pipecat's streaming TTS |
| Safety & civic (C50–C58) | 9 | C57 (Postgres, Alembic), C58 (transfer to a human) |
| Telemetry & ops (C59–C65) | 7 | C59–C62, C65 |
| Statewide civic (C66–C79) | 14 | C66 (post-call step), C74 (telephony), C76 (Dograh's text test chat), C77 (QA), C78 |

About 35 of the 79 concepts get a reusable file, library or pattern. The civic core (routing, consent, honest states, Tamil language) stays ours. That's also where the product's value is.

## 5. Adopt-before-build table for build 6
| Do | Instead of | Gate |
|---|---|---|
| TEN VAD (Silero if Tamil results are worse) behind the existing VAD seam | OVD's energy detector | Our 89 WAVs: speech-onset and offset error ≤ 100 ms median; no turn on silence or noise-only clips |
| Smart Turn v3.2 int8 ONNX for end of turn, with C9 waits per slot | Rule-based end of turn | Tamil turn set: `unfinished` recall ≥ 90%; end of speech to first audio median down from 1.3 s |
| Turn starts after 2 words (from Dograh), except stop words, which act at once | Any sound = barge-in | Backchannel clips don't interrupt; "நிறுத்து" stops playback < 300 ms |
| Tamil `finished`/`unfinished`/`wait` test set (TEN format) | Nothing | Committed as a golden file; runs in CI |
| Spoken-output guard (port of Dograh's) | Ad-hoc strip | No JSON, ID or markdown reaches TTS in the golden runs |
| Post-call extraction and QA as a budgeted worker step (Dograh pattern) | Outbox inside the turn handler | Already milestone G; cite the pattern |

**Bigger option, later:** move OVD's media loop onto Pipecat itself, as Dograh did. This gets C8, C12, C16 and C48 in one go, but it's a rewrite of the voice loop. Not for build 6; decide after build 6's live rerun.
