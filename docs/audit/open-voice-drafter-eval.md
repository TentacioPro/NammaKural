# Evaluation: Open-Voice-Drafter (`open-voice-drafter (1).zip`)

Audited 28 Nov 2026. The archive was extracted to a scratch folder and its requirements were installed into an isolated scratch venv (Python 3.11). Nothing was copied into this repo. It is compared against `voice/grievance-e2e-flow-v1` ("NammaKural"), the Kimi stack ([kimi-agent-stack-eval.md](kimi-agent-stack-eval.md)) and the 65-concept tree map.

## What it is

About 11,400 lines: FastAPI backend, YAML configuration, a React/Vite studio plus a single-file `studio.html`, and eval tooling.

| Layer | What's there |
|---|---|
| Orchestrator | `core/orchestrator.py` `VoiceOrchestrator.process_utterance` runs a fixed deterministic sequence: consent gate, then HUMAN_HANDOFF lock, then PII firewall and sentiment, then P0/P1 safety, then NLU and entity graph, then digression, then slot patch, then parallel read-only tools, then seal on double confirm, then the LLM (phrasing only), then normalizer and TTS, then persist and telemetry |
| Flow | `config/workflows/grievance_v1.yaml`: slots, kinds, `depends_on` DAG, per-slot rephrase and fallback, confirmation bound to revision |
| Config | Every behavior in YAML (`providers`, `locales`, `channels`, `vocab_packs`), with revisions, restore and hot reload |
| Providers | Tier 0 local fakes; real adapters for Sarvam (Saaras, Bulbul, sarvam-m), Deepgram, Gemini, local Gemma, and Plivo telephony helpers; swappable from the studio |
| Transport | `/ws/voice/{id}` (ElevenLabs-style events), `/ws/telephony/plivo/{id}`, Plivo answer XML, ICE-servers endpoint |
| Post-call | `post_call/outbox_worker.py`: transactional outbox, contract validation, duplicate clustering, formal petition, then either an authorized API webhook with receipt or an honest `handoff_package` (`submitted: false`), plus audit log and DLQ |
| Ops | Kill switch, drain, concurrency cap, HITL takeover and handback, MCP tools with an approval gate, subagent transfer, canary rollback |
| Quality | `qa/voice_qa_simulator.py`, `eval/eval_gate.py`, WAV replay harness, vocab miner, compiler and gate, a "self-improvement" loop, listening rubric |

## What I ran

- **Unit tests:** `pytest tests` gives **25 passed, 1 failed**. The failure (`test_tamil_tanglish_agglutinative_resolution_and_spoken_digits`) is a Windows `UnicodeDecodeError` from reading YAML without `encoding="utf-8"`. It's an environment bug, but it would fail on any Windows machine, including yours.
- **Eval gate:** `eval/eval_gate.py` reports `passed: true`, 3 golden cases, and WAV replay transcripts "pipe leak in Ward 12" and "street light out in Ward 14".
- **Concept audit:** `eval/audit_65_concepts.py` reports nearly every pillar "wired_live".
- **Conversation probes:** I ran real conversations through the HTTP turn API, first with the default English config and then with the bundled Tamil locale and vocab pack.

### Probe results (Tamil locale active)

| Input | Result | Verdict |
|---|---|---|
| English: name, phone, "street light not working … ward 170 adyar", yes, yes | Category, jurisdiction and agency resolved; double confirm; case moves to `CHANNEL_OPENED` | Works |
| "Tower Park pakkathula streetlight eriyala, rendu naala" | "Konjam theliva kekala — May I have your name…" with every slot still missing | Fails: the issue and place are lost and it asks for a name first |
| "en number onbathu ettu naalu onnu" | Phone not understood; after 3 tries it suggests typing | Spoken Tanglish digits unsupported |
| "கரண்ட் கம்பி தண்ணில விழுந்து கிடக்கு, ஷாக் அடிக்குது" (live wire in water, shocking) | "I've noted this as a **water supply issue**. May I have your name…" | **P0 hazard missed** |
| "இந்த பிரச்சனையை தீர்த்து வையுங்க" (please solve this problem) | "Idhu avasara thee/gas emergency! … 101" | **False fire alarm**: the same "தீ" substring bug as Kimi |
| Any Tamil locale reply | English prompts with Tanglish fillers ("Sari, note panniten. What phone number should…") | Prompts live in the English workflow YAML |

## The gates are not honest

This matters most, because it is what makes the build look complete:

1. **The default ASR doesn't listen to audio.** `LocalCPUStreamingASR.finalize` returns `hint_text`, the string the test passes in. The eval gate's WAV-replay "transcripts" are those hints (`eval_gate.py:56-57`). The 8 kHz and 16 kHz replays prove that resampling and VAD run, not that anything was recognized.
2. **The default TTS is sine-wave tones** (`adapters/tts.py`: two sine partials with a Hann envelope).
3. **The 65-concept audit is hardcoded.** `audit_65_concepts.py` runs 3 probes, then emits fixed numbers such as `"wired_live": 6 if p1_ok else 0` with prose "verified_by" claims.
4. **The live socket never transcribes.** `/ws/voice` sends `user_audio_chunk` frames only to VAD and barge-in. The text conversation happens only when the client sends a typed or dictated `utterance`. The React playground streams 48 kHz mic PCM and nothing transcribes it. `studio.html` dictates through the browser's SpeechRecognition set to **`en-US`**.
5. **The phone path is silent.** `/ws/telephony/plivo` does VAD and clear-audio only. There is no ASR, no `process_utterance` and no TTS back to the caller.
6. **The Sarvam adapter has never worked end to end.** STT posts raw headerless PCM as `turn.pcm`, which Sarvam's REST API likely rejects. TTS treats the returned base64 audio (I believe WAV) as raw PCM. A synchronous `httpx.post` runs inside the async turn. `stream_ws_tts` is indented under `create_sarvam_llm` after its `return`, so it is dead code. `bulbul:v4-flash` is unverified; our repo uses `bulbul:v3`.
7. **No Tamil Nadu reality.** The channel is `civic-portal.example.org`, jurisdictions are a few Chennai aliases, and there are no district, local-body or department taxonomies.
8. **It's a form wall by voice.** The workflow asks for name, then phone, before the issue (violates I3), and requires both even for channels where the citizen self-identifies.

## Concept coverage

| Pillar | Real status | Notes |
|---|---|---|
| 1 Media & DSP | Partial | `scipy` polyphase resampling with a narrowband flag and client DSP flags are real. No SFU in the default path. Plivo frames are parsed but go nowhere |
| 2 Turn-taking | Partial (best of the three) | `TurnCoordinator` (370 lines) with per-slot endpointing, pause hold, backchannels and handoff lock is wired into the WS, though driven by a heuristic RMS VAD |
| 3 ASR, vocab & NLU | Gap in the live path | Fake ASR. The entity graph and vocab packs work in English; Tanglish does not |
| 4 Guided flow | Done (strongest) | Declarative DAG, invalidation, retry breaker with rephrase and fallback, digression, compound intent, tool authorization |
| 5 Tools & agency | Done structurally | `DynamicToolEngine` with parallel read-only tools, MCP approval gate, webhook tools, subagents. Only 2 built-in tools |
| 6 Tamil speech | Gap | Tone TTS by default; a Tanglish phrase pool; no Tamil-Unicode `tts_text` |
| 7 Safety & post-call | Partial | Consent, wipe, audit and outbox are real. The hazard table is wrong for Tamil. The channel is a placeholder |
| 8 Telemetry & ops | Partial | Real Prometheus, OTel, kill switch and canary. The "QA" and "eval" claims rest on hint text |

## Three builds side by side

| | NammaKural branch | Kimi stack | Open-Voice-Drafter |
|---|---|---|---|
| Runs | Yes | No (core import fails) | Yes |
| Real Tamil voice in, voice out | **Yes** (Sarvam STT + Bulbul) | No | No (fake ASR, tone TTS) |
| Architecture shape | Organic, two stacks | Concept-labeled skeleton | **Closest to target**: deterministic orchestrator, config-driven, post-call outbox |
| Tamil/Tanglish understanding | Narrow but real | Partial helpers | English only in practice |
| Post-call pipeline | Citizen handoff + reported reference | None | **Outbox + validation + clustering + DLQ + audit** |
| Telephony | None | None | Plivo entry point (silent) |
| Operator tooling | Read-only pages | None | **Studio, HITL takeover, config revisions** |
| Honesty of gates | Real golden gate (34/35) | Unit tests only | Hint-based eval, hardcoded audit |
| TN civic data | GCC contract, 122 e-Sevai codes, 38 district homepages | 7 entities | Placeholder |

## Verdict

Open-Voice-Drafter has the right skeleton: a deterministic orchestrator with the LLM as phraser only, everything in config, an honest case lifecycle and a real outbox. It's the best base for the second build. It is not a working voice agent: it can't hear Tamil, can't speak Tamil, and grades itself with text it wrote. NammaKural is the opposite: a messy shape, but the real Tamil voice loop and the real TN data.

**Recommendation:** use OVD as the base repo and transplant NammaKural's proven organs into it (the Sarvam voice loop, Tamil `tts_text` generation, the GCC contract, the TN catalogs, the 35 golden cases). Make the gates honest before building anything new. The customized prompt is [docs/build/OVD_BUILD_PROMPT.md](../build/OVD_BUILD_PROMPT.md).
