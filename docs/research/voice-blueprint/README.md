# Full-stack voice agent blueprint, build 5 gaps, and where we stand (29 Nov 2026)

Research ran from 13:28 to about 13:45 IST, with five agents in parallel and the build 5 code audit done here.

**Files in this folder:**
- `blueprint.html`: open it in a browser to filter by layer and status and search everything;
- `BLUEPRINT.json`: machine-readable, built from `blueprint_data.py` + `criteria_more.py` + `references.json` by `build_blueprint.py`, then `render_html.py`;
- `BIASES_IN_THE_79.md` + `bias_check.py`;
- `LAYERS.md`;
- five survey reports (`oss-*.md`).

Repo clones (1.1 GB) and the build 5 extract are in `D:\NammaKural\scratch\` (git-ignored). The survey reports cite paths inside those clones.

## 1. The new map in numbers
| | Old map | New blueprint |
|---|---|---|
| Concepts | 79 | **253**: 239 generic in 23 layers (A–W), plus 14 product-specific (Z) |
| Criteria | 254 | **539**: 525 generic, at least 2 per concept |
| Generic concepts with no old equivalent | – | **147** |
| Old concepts mapped into the new map | – | 79 of 79 |
| Concepts citing reference code in an open repo | 0 | 74 |

**What was wrong with the 79** (details in `BIASES_IN_THE_79.md`):
- 34 concepts were worded as civic workflow, 31 as Tamil, 11 named a vendor and 13 froze a number in the title.
- It was written outward from the bugs we had seen, so whole layers were absent: product design, client SDK, knowledge, platform, reliability, governance.
- Security, testing and the LLM layer were thin.
- The new map states capabilities. Vendors and defaults sit in references, numbers in criteria, Tamil in test data, and civic rules in layer Z.

## 2. Build 5 against the new map
Status of the **239 generic concepts**, from reading build 5's code (`open-voice-drafter (5).zip`) and the build 4 live trace:

| Missing | Stub or fake | Partial | Built, unverified | Verified | Not needed yet |
|---|---|---|---|---|---|
| 98 | 23 | 88 | 22 | **0** | 8 |

**Nothing is verified with live evidence.** Golden 35/35 and live golden 20/20 are text runs through the orchestrator. They don't exercise audio, turn-taking, transport, load or failure.

**Weakest layers** (missing + stub / total):
- Q testing: 16/24.
- E turn-taking: 12/16.
- C transport: 10/14.
- O security: 8/17.
- U platform: 7/10.
- L runtime: 7/11.
- B client: 7/10.
- V reliability: 6/9.

### The ten root causes
Most of the 46 live findings trace back to a handful of structural problems. Fixing symptoms one prompt at a time has kept them alive.

1. **Half-duplex loop.** `backend/api/app.py` `voice_websocket` handles each message to completion: it waits for speech-to-text, the LLM, the outbox and the whole TTS send before it reads the next input frame. Speech-to-text isn't fed while the agent speaks. So server-side barge-in can't work, and stop words go unheard while the agent talks (L17, L42). Concepts L1, L11, E3, E10, E15.
2. **Nothing streams.** The adapter called `SarvamSaarasStreamingASR` buffers the utterance and POSTs a WAV after end of turn. The LLM call is non-streaming. Every LLM, speech-to-text and TTS request opens a new HTTP client. That's where the 1.3 s median goes. Concepts F1, F2, H2, K1, M4, M5, F12.
3. **Home-made English heuristics where models exist.** The speech detector is RMS energy plus zero-crossing rate. End of turn is an English regex on trailing "and/or/but". There's no Tamil at all in turn-taking. Concepts D3, E1, E2, E5, E7.
4. **Fake success signals** (honesty rule H1–H6):
   - sandbox sends mint `SBX-…` receipts and set the case to VERIFIED (`post_call/outbox_worker.py`);
   - "OTLP" tracing is an in-memory ring buffer with no exporter;
   - ARCHITECTURE.md claims streaming and LiveKit, which the code doesn't have;
   - LLM failures fall back silently to templates.

   Concepts I10, Z5, R1, W1, H7.
5. **No security baseline.**
   - Callers: clients choose their own session ID in the URL, with no session auth.
   - Operators: RBAC trusts a role header and **passes when `OVD_OPS_API_KEY` is unset**.
   - Web: CORS is `*` with credentials.
   - Secrets: compose ships `changeme_in_prod`, Grafana `admin/admin` and a placeholder TURN secret.
   - Transport: no TLS.
   - Build: unpinned dependencies, the container runs as root, and tests are copied into the image.

   Concepts O1, O2, O3, O4, O11, O12, O15, U1.
6. **One process, state in memory.** Turn coordinators live in a Python dict. The app writes SQLite while compose starts an unused Postgres. There's no drain, no shared session store, no dispatch and no second worker, so a restart drops every call. Concepts L3, L7, U4, U10, P2.
7. **Post-call work in the call path.** `outbox_worker.process_once` runs inline in the WebSocket handler, with no lease, checkpoints or sweeper, and no separate fields for call status and disposition. Concepts I9, L10, P8.
8. **An LLM layer without guard rails.**
   - No structured output or schema validation.
   - No grounding check, hence the made-up streets and pothole (L39–L41).
   - No prompt version recorded per call.
   - Two-question replies (L46).

   Concepts H3, H4, H9, G9.
9. **Weak client.**
   - Capture uses the deprecated `ScriptProcessor` with a forced 16 kHz AudioContext.
   - Audio travels as base64 PCM inside JSON, one message per frame each way.
   - No reconnect, no device-change handling, no played-position report.

   Concepts B1, B2, B4, B9, K5, L4.
10. **No measurement system.** There's none of the following:
    - WER;
    - a turn-taking test suite;
    - load or fault tests;
    - a coverage matrix (one male speaker, mostly with headphones);
    - judge calibration;
    - alerts.

    That's why 0 of 253 concepts can be called verified. Concepts Q5, Q6, Q8, Q9, Q13, Q15, R4.

All 25 stubs: B1 B9 C1 C5 C7 C13 D3 E3 F1 H7 I9 I10 L1 L10 O2 O3 O11 O15 P2 R1 T1 T2 U1 Z5 Z12. Each has its evidence line in `blueprint.html`.

## 3. How the open-source stack moves the wheel
Five surveys, about 30 repos read in code (`oss-frameworks.md`, `oss-platforms.md`, `oss-speech.md`, `oss-eval-observability.md`, `oss-telephony-infra.md`). The pattern across the mature projects:

- **The runtime is a frame pipeline, not a request handler.** Pipecat (17.5k stars, BSD-2) and LiveKit Agents (15.4k, Apache-2.0) run input, processing and output as concurrent tasks. Messages come in priority classes: system signals such as interruptions bypass the queue. Every spoken utterance has a handle that can be cancelled. Root causes 1 and 9 are solved here by design.
- **Turn-taking is a set of named strategies with defaults** (LiveKit `voice/turn.py`, Pipecat turn strategies):
  - endpointing waits 0.5–3.0 s, adapting to the caller's pauses;
  - an interruption needs 0.5 s of speech or a minimum word count;
  - after a false interruption, 2 s of silence resumes the agent;
  - backchannels go into a separate frame that stays out of the LLM;
  - caller input can be muted during tools and the greeting;
  - an empty turn gets a "please repeat".
- **Speech services are streaming adapters behind one interface.** Pipecat already ships **`SarvamRealtimeSTTService` (WebSocket, saaras:v4), Sarvam Bulbul v3 TTS and a Sarvam LLM service**, plus SmallWebRTC, SIP, and phone serializers for Exotel, Plivo and Twilio. Our provider choice is already supported upstream.
- **Platforms add the product layer on top.** Dograh (6.3k, BSD-2, built on Pipecat):
  - a graph builder with a publish gate;
  - a config frozen per call;
  - durable post-call steps with a lease and checkpoints;
  - a webhook outbox with dead letter and side-effect receipts;
  - sampled QA with fixed tags;
  - prompt replay over past calls;
  - A/B splits;
  - nine carrier adapters, including Exotel and Vobiz;
  - Helm charts with autoscaling.

  AVA is the strongest on Asterisk telephony. Bolna adds Indian speech providers and shadow-mode language ID.
- **Testing is layered.** Pipecat evals cover scripted turns, LLM-persona callers in text or audio, timed barge-in, `--repeat N` pass rates, and judging stored production calls. LiveKit has `AgentSession.run(...).expect`, mock tools, judges and toxiproxy fault injection in CI. DeepEval ships about 35 voice metrics. tau2-bench runs voice ablations in 6 languages.
- **What nobody ships**, so it's ours to build:
  - a Tamil turn model and streaming Tamil open ASR (Sarvam hosted is the path);
  - Tamil text normalisation and its reverse (use NeMo's `hi_en` grammar as a template);
  - judge calibration;
  - consent and retention jobs;
  - PII redaction of transcripts;
  - RBAC with an operator audit log;
  - environments with approvals;
  - client-clock latency;
  - deterministic gates before side effects;
  - regulator rules (DND, number series).

**Licence traps found:**
- TEN VAD and TEN Turn Detection: Agora non-compete; Turn Detection also bars running on end-user devices.
- LiveKit's turn-detector model: LiveKit Model License.
- Non-commercial weights: F5-TTS, XTTS-v2, MMS.
- Piper is GPL-3; Phoenix is Elastic-2.0; Langfuse `ee/` is commercial.
- GPL/MPL/AGPL telephony: Asterisk, Kamailio, FreeSWITCH, mod_audio_stream.

## 4. Where we stand
- **As a product, build 5 is a text-driven prototype with a voice front.**
  - What's right: the civic logic (flow graph, slot skipping, safety table, consent and wipe, PII firewall, epochs) is real and tested in text.
  - What isn't production-grade: everything that makes it a voice system in production. That covers transport, streaming, turn-taking, client, runtime, security, scale and measurement.
  - On the new map, 121 of 239 generic concepts are missing or stubbed, and none are verified.
- **The biggest single lever:** stop building the voice runtime. Moving the OVD core onto Pipecat would address root causes 1, 2, 3 and 9 and part of 6 at once. That covers:
  - the frame pipeline, interruption and backchannel strategies, and Smart Turn;
  - Sarvam streaming speech-to-text and TTS adapters that already exist;
  - SmallWebRTC/SIP transports and the evals framework.

  Our own code would keep the civic core, honesty rules and Tamil assets as processors and tools. Dograh is the worked example of a product on Pipecat (BSD-2), and its post-call, outbox, receipts, QA and versioning files can be copied.
- **Iteration 6 as written** (F data, G post-call, H intake, I location, J API, K measurement) keeps building on the half-duplex loop. Its milestones are still needed, but on the new runtime. G should copy Dograh's lease, checkpoints and outbox; K should start from Pipecat evals and jiwer.
- **Not code:**
  - Round 2 closes 30 Nov 23:59 IST; the deck, video, deploy and form are still open;
  - delivery partners (W5);
  - DPDP review (W9);
  - India telecom rules for any outbound calls: 140/1600/160 series, DLT. Details to verify.
