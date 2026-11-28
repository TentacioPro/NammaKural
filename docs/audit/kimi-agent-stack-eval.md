# Evaluation: Kimi "Open-source Agent Stack" (`nammakural-agent`)

Audited 28 Nov 2026 from `Kimi_Agent_Open-source Agent Stack.zip`. The archive was extracted to a scratch folder and nothing from it was copied into this repo. Compared against `voice/grievance-e2e-flow-v1` at `cca7c1d` and the 65-concept tree map ([voice-gap-assessment.html](voice-gap-assessment.html)).

## What it is

About 2,600 lines of Python in 22 source files, plus 3 JSON state packs and 1 test file. Every module is annotated with tree-map concept numbers (#1–#65), so it reads as a direct implementation of the auditor HTML. It is a fully open-source, no-API-key design:

| Layer | Choice |
|---|---|
| Transport | LiveKit agent worker (`livekit_worker.py`), compose with coturn, Postgres + PostGIS, OTel collector, Prometheus |
| VAD | Silero via `torch.hub`, falling back to an energy threshold |
| ASR | `faster-whisper` small, int8 CPU, chunked into "streaming" partials |
| LLM | `TieredLLM`: local OpenAI-compatible endpoint, then cloud, then `OfflineFSM` Tamil templates |
| TTS | Piper, synthesized clause by clause |
| Orchestration | `VoiceSession`: inbound/outbound queues, epochs, endpoint task, speak task |
| Dialog | `WorkflowGraph` loaded from `workflow.towerpark.json`, plus `SlotMemory`, `CircuitBreaker`, `DigressionStack`, `mission_state_card`, `visible_tools` |
| Safety | `HazardClassifier` table, `PrivacyFirewall`, `ConsentState`, `CaseLifecycle`, `ChannelContract` |
| API | FastAPI: `/v1/telemetry/playback`, `/v1/consent/*`, `/v1/cases/transition`, `/v1/providers`, `/metrics`, `/healthz` |

There is no frontend, no HTTP or WebSocket voice endpoint and no Dockerfile. Also missing are `ops/livekit.voice.yml`, `ops/coturn.conf`, `ops/migrations/` and a Piper Tamil model (`models/ta-medium.onnx`), all of which the compose file references.

## Does it run end to end? No

Checked with Python 3.13.5 (the repo's `.venv`):

- **Tests:** `pytest tests/test_voice_core.py` gives **13 passed, 3 failed** (`test_turn_coordinator_guards`, `test_slot_rollback_graph`, `test_circuit_breaker`).
- **The orchestrator can't be imported.** `import backend.voice_v1.session` fails with `ModuleNotFoundError: backend.contracts` (wrong relative import). `media/replay.py` fails the same way. The whole live path is dead on arrival.
- **`audioop` is gone in Python 3.13.** Downmixing, resampling, the VAD energy fallback, comfort noise and Piper resampling all depend on it. The archive's `.pyc` files show it was built on 3.12.

Blocking logic defects found by reading and probing:

1. **The LLM never sees what the citizen said.** `_handle_turn` sends only `SYSTEM_PREFIX` plus the mission-state card. The utterance is not in the messages.
2. **The ASR final transcript drops most of the utterance.** `_pump` transcribes and clears the buffer every second, and `flush_final` transcribes only the remaining tail, which is under 1 s. The session never reads the partials. Separately, `_pump` stores a `(text, conf)` tuple as `asr_raw`.
3. **Consent never reaches the session.** `push_audio` drops every frame unless `VoiceSession.consent.mic` is true, and nothing sets it. The API's `/v1/consent/grant` writes to a separate `SESSIONS` dict. `consent_grant` is also inverted: once mic is granted, no other scope can be granted.
4. **Dependency rollback (#28) is backwards.** `WorkflowGraph.load` builds `edges = {ward: [landmark], agency: [landmark], confirm: [landmark, ward, agency]}`. Changing the landmark therefore invalidates nothing, which is the failing test.
5. **Mutating tools are always visible.** `VoiceSession.MUTATING_PREREQS = {}`, so `visible_tools` hides nothing in the live session. The unit test passes only because it supplies its own prerequisites. `run_tools` is never called, and LLM tool calls are ignored.
6. **Hazard false positive.** The P0 key `"தீ"` (fire) is substring-matched, so "இந்த பிரச்சனையை தீர்த்து வையுங்க" ("please solve this problem") routes to fire service 101. I reproduced this.
7. **Privacy firewall over-redacts.** Every 4–6 digit run becomes `[REDACTED_CODE]`, including helpline `1913` and years.
8. **The LiveKit worker is not real.** `register_audio_track` is not a LiveKit API (the comment says "simplified"), no outbound track is ever published, `@ctx.room.on` is given an async callback, and `frame.codec` doesn't exist on LiveKit frames.
9. **Blocking ASR on the event loop.** faster-whisper runs synchronously inside the asyncio loop and stalls every task in the room.
10. **Silero VAD effectively never runs.** It requires exactly 512-sample frames, but LiveKit's 10 ms frames resample to 160 samples, so it always falls back to energy. `torch` is not in requirements, and the model is fetched from GitHub at runtime.
11. **Observability is only partly wired.** `TraceMiddleware` is never added to the app, `init_otel()` is called without an endpoint, `obs.span(...)` is started without `with` in the session (spans never end), and `async_stage_timer` has no `__init__`.
12. **The workflow asks for a phone number by voice** (`phone` is required). That conflicts with the citizen-led handoff, where the GCC portal collects the phone and OTP itself.

**Quality risk worth stating:** faster-whisper small on Tamil/Tanglish speech and Piper for Tamil voice are both much weaker than Sarvam Saaras/Bulbul. I don't believe Piper publishes an official Tamil voice, and the archive includes none. The fully open-source choice trades away the one thing the demo is judged on: how Tamil sounds and how well it is understood. The `SYSTEM_PREFIX` Tamil also reads machine-translated (for example "நெகிழி Tanglish", where நெகிழி means "plastic").

## Concept-by-concept vs our branch

**Ideas that are cleaner than ours and worth harvesting** (reimplemented in our code, not copied wholesale):

| Concept | Kimi piece | Why it helps us | Fix needed first |
|---|---|---|---|
| #24 Tamil numbers & IST dates | `nlu.parse_tamil_numbers`, `parse_relative_date` | We have nothing for this | None. Add Tanglish forms (onnu, rendu, nethu) |
| #23 Ambiguity fails closed | `EntityGraph.resolve` returns `None` when the top two scores are close | Our RapidFuzz match can guess | None |
| #21 Repair denylist | `RepairLexicon` + `REPAIR_DENYLIST` (never rewrite negation or உறுதி) | Safe-by-default rule | None |
| #31 Retry breaker | `CircuitBreaker` (rephrase, narrow, fallback) + similarity loop check | We have no per-slot counter | Off-by-one versus its own test |
| #33 Mission state | `mission_state_card` (missing_slots, recent_openers, revision) | Fixes repeated openers | None |
| #26/#28 Declarative slots | `workflow.towerpark.json` + `SlotMemory.fill` revision reset | Data-driven rollback | Invert the edge direction; drop `phone` |
| #46/#47/#49 Speech normalizer | Loanword map, markdown/emoji strip, `group_digits`, `split_clauses` | Complements our `_normalize_tamil_tts` | Don't throw an error on Latin-heavy text; transliterate instead |
| #15 Stop-word guard | "bus stop" false-positive regex | Our `nlu.py:177` would stop on "bus stop" | None |
| #50 Consent scopes | `ConsentState` (mic, text, GPS, attachments) + withdraw | Finer than our single flag | Wire to the server default |
| #55 Lifecycle wording | `CaseLifecycle.spoken_claim` per status | Keeps what the agent says honest | None |
| #54 Contract readiness | `ChannelContract.is_ready` lists unknown fields separately | Shows unknowns on the handoff sheet | None |

**Where our branch is already ahead:** a working React voice UI, Sarvam STT/TTS with an edge-tts fallback, a LangGraph workflow that receives the utterance, revision-bound double confirmation with attachment linking, real mobile sign-in, the GCC contract sourced from the public form, golden-gate session evals (34/35), call telemetry pages, and a LiveKit worker with real adapters.

**Where both are at the same scaffold level:** `TurnCoordinator` epochs, stale-result gating, tool registry and prefetch, comfort noise, and the TTFA endpoint. Both versions follow the same spec almost line for line.

## Verdict

Don't adopt this as the base. It is a well-labeled concept skeleton, not a working system: its central session can't be imported, and even once fixed the LLM would answer without hearing the citizen. Making it run end to end means fixing items 1–5 and 8–10, writing a frontend and transport, and accepting weaker Tamil ASR/TTS. That's more than the two days left.

Treat it as a pattern library. Port the harvest table into our live path, with tests in our own suite. Items #24, #23, #31, #33 and the stop-word guard are about half a day together and land directly on the before-30-Nov list.
