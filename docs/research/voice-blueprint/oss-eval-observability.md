# Open-source evaluation, testing, simulation and observability for voice agents

Dated 29 Nov 2026. Covers blueprint layers M, P, Q, R, S, V and W from [LAYERS.md](LAYERS.md).

## How this was checked

- Stars, licence, last push and archive state come from `gh api repos/OWNER/REPO` on 29 Nov 2026.
- Code was read for LiveKit Agents, the LiveKit CLI, Pipecat and Dograh (shallow clones in `D:\NammaKural\scratch\oss\`).
- DeepEval, promptfoo, tau2-bench, LangWatch Scenario, Inspect, Opik, Ragas, Full-Duplex-Bench and the OTel GenAI conventions were checked through `gh api` directory listings and a few raw files. No clone.
- Langfuse, Phoenix, Helicone, OpenLLMetry, MLflow and openai/evals were checked for stats, licence and top-level layout only. Feature notes for them are from their public docs and are marked "docs".
- Nothing was installed or run.
- The bar was 500 stars and a push in 2025 or 2026. Repos below it are in the watchlist, not the main table.

## Summary table

| Repo | Role | Stars | Licence | Last push | Multi-turn | Audio | Simulated user | LLM judge | CI |
|---|---|---|---|---|---|---|---|---|---|
| livekit/agents | Framework with test and judge helpers | 15,400 | Apache-2.0 | 2026-11-29 | Yes | Via `lk agent simulate audio` | Yes, via CLI | Yes, pass/fail/maybe | Yes, pytest + workflow |
| livekit/livekit-cli | `lk agent simulate`, `lk perf agent-load-test` | 387 (below bar, kept as part of LiveKit) | Apache-2.0 (gh says NOASSERTION) | 2026-11-27 | Yes | Yes, with noise, bad mic, packet loss, SIP | Yes, persona model | Yes, hosted | Yes, exit code |
| pipecat-ai/pipecat | Framework with `pipecat eval` harness | 17,504 | BSD-2-Clause | 2026-11-29 | Yes | Yes, Kokoro TTS user, Moonshine/Whisper STT judge | Yes, LLM persona | Yes, pluggable classifier + local explainer | Yes, `results.jsonl`, `--repeat N` |
| dograh-hq/dograh | Voice platform with post-call QA and STT bench | 6,287 | BSD-2-Clause | 2026-11-28 | Post-call only | STT bench only | No | Yes, QA node, JSON tags and 1-10 score | No |
| confident-ai/deepeval | Eval framework with voice connectors and voice metrics | 19,726 | Apache-2.0 | 2026-11-27 | Yes | Yes, many audio and timing metrics | Yes, `ConversationSimulator`, interruptions | Yes, G-Eval, DAG, conversational | Yes, pytest |
| promptfoo/promptfoo | Config-driven evals and red-teaming | 27,798 | MIT | 2026-11-29 | Yes | Realtime and ElevenLabs agent providers | Yes, `simulatedUser` provider | Yes, `llm-rubric` and others | Yes, CLI and GitHub Action |
| sierra-research/tau2-bench | Tool-use agent benchmark with full-duplex voice | 2,533 | MIT | 2026-11-21 | Yes | Yes, full duplex, 6 languages incl. Hindi | Yes, voice user simulator | Post-hoc judges; reward is rule-based | CLI |
| langwatch/scenario | Agent simulation testing library | 1,038 | Apache-2.0 | 2026-11-28 | Yes | Yes, `voice/` module (VAD, STT, TTS, interruption) | Yes, `UserSimulatorAgent` | Yes, `JudgeAgent` | Yes, pytest/vitest |
| langwatch/langwatch | LLM observability and eval platform | 5,059 | Apache-2.0 | 2026-11-29 | Yes | Not checked | Through Scenario | Yes | Yes |
| UKGovernmentBEIS/inspect_ai | General eval framework | 3,364 | MIT | 2026-11-28 | Yes, agent solvers | `ContentAudio` input type | Possible via solvers | Yes, model-graded scorers | Yes, CLI |
| comet-ml/opik | Tracing, evals, simulation | 23,525 | Apache-2.0 | 2026-11-29 | Yes | Not checked | Yes, `opik.simulation.SimulatedUser` | Yes | Yes, pytest integration (docs) |
| vibrantlabsai/ragas (was explodinggradients) | RAG and agent metrics | 16,459 | Apache-2.0 | 2026-11-14 | Yes, multi-turn samples | No | No (docs) | Yes | Library |
| openai/evals | Eval registry | 19,821 | Custom (NOASSERTION) | 2026-04-14 | Limited | No | No | Yes, model-graded | Slow-moving |
| langfuse/langfuse | Tracing, sessions, scores, datasets, annotation queues | 37,962 | MIT core, `ee/` commercial | 2026-11-29 | Sessions | Media attachments (docs) | No | Yes, managed evaluators | Experiments via SDK |
| Arize-ai/phoenix | Tracing and evals | 12,475 | Elastic-2.0 | 2026-11-28 | Sessions | Not checked | No | Yes, `phoenix-evals` | Experiments |
| Arize-ai/openinference | OTel instrumentation for LLM apps | 1,343 | Apache-2.0 | 2026-11-28 | n/a | n/a | n/a | n/a | n/a |
| traceloop/openllmetry | OTel instrumentation for LLM SDKs | 7,559 | Apache-2.0 | 2026-11-26 | n/a | n/a | n/a | n/a | n/a |
| Helicone/helicone | Proxy gateway, cost and request logging | 6,294 | Apache-2.0 | 2026-11-26 | Sessions | No | No | Basic (docs) | No |
| mlflow/mlflow | Tracing and GenAI evaluation | 29,012 | Apache-2.0 | 2026-11-29 | Yes (docs) | No | Not checked | Yes | Yes |
| open-telemetry/semantic-conventions-genai | GenAI span, metric and event names | 571 | Apache-2.0 | 2026-11-29 | `gen_ai.conversation.id` | Realtime session and audio token counts | n/a | `gen_ai.evaluation.result` event | n/a |
| jitsi/jiwer | WER, CER, MER, WIL, alignment | 949 | Apache-2.0 | 2026-09-03 | n/a | Text only | n/a | No | Library |
| Picovoice/speech-to-text-benchmark | STT accuracy and speed benchmark | 699 | Apache-2.0 | 2026-11-16 | n/a | Yes | n/a | No | Scripts |
| SIPp/sipp | SIP signalling and RTP load generator | 1,161 | GPL-2.0-or-later | 2026-11-23 | n/a | RTP replay from pcap | No | No | CLI |
| pion/webrtc | Go WebRTC stack, base for custom load bots | 16,935 | MIT | 2026-11-27 | n/a | Yes | No | No | Library |

Note: the old `open-telemetry/semantic-conventions` repo (697 stars) now says the GenAI conventions moved to `semantic-conventions-genai`.

### Watchlist (real work, below the star bar)

| Repo | Stars | Why it matters |
|---|---|---|
| DanielLin94144/Full-Duplex-Bench | 358 | Pause handling, backchannels, smooth turn-taking, user interruption, overlap. v2 runs live over WebRTC with an AI examiner. v3 adds tool use with real disfluent speech. |
| MatthewCYM/VoiceBench | 413 | Spoken-instruction benchmark for speech LLMs, with speaker, noise and content variations. |
| AudioLLMs/AudioBench | 334 | Audio LLM benchmark. Last push May 2026. |
| huggingface/open_asr_leaderboard | 290 | Reference STT scoring code and normaliser choices. |
| kurianbenoy/whisper_normalizer | 81 | Has `indic.py`. Whisper's basic normaliser can strip Indic vowel signs and distort WER. |
| anoopkunchukuttan/indic_nlp_library | 654 | Indic script normalisation. Last push 2024, so it fails the date bar. |
| AI4Bharat/vistaar | 101 | Indic ASR benchmark sets and scoring. |
| shiguredo/zakuro | 47 | WebRTC load tester (SFU clients). |
| webrtc/KITE | 479 | WebRTC interop and load testing. Archived. Do not adopt. |

GitHub search for "voice agent evaluation", "voice agent testing", "simulated caller" and "full duplex benchmark" returned only repos with 0 to 50 stars. The real voice testing work lives inside the big frameworks and eval libraries above.

## Per-tool notes

### LiveKit Agents (`livekit/agents`)

- Role: in-process agent tests, LLM judges and judged simulations.
- Text tests: `AgentSession.run(user_input=...)` returns a `RunResult`. `result.expect` asserts the event stream in order: messages, function calls, call outputs, handoffs. File: `livekit-agents/livekit/agents/voice/run_result.py`.
- `ChatMessageAssert.judge(llm, intent=...)` grades one reply with an LLM (same file, around line 989).
- `mock_tools(agent, {...})` replaces tools, for example to make a tool raise. Used in `examples/drive_thru/simulation.py`.
- `fake_job_context()` runs an agent with no worker. File: `livekit-agents/livekit/agents/testing.py`.
- Judges: `livekit-agents/livekit/agents/evals/judge.py`. Built-ins are task completion, handoff, accuracy, tool use, safety, relevancy, coherence and conciseness.
- How the judge works: a forced `submit_verdict` tool call returns `pass`, `fail` or `maybe` plus a reason. Temperature is 0 where the model allows it. Each verdict is an OTel span with `gen_ai.evaluation.name` and score label.
- `JudgeGroup` in `evals/evaluation.py` combines judges with `all_passed`, `majority_passed` or `none_failed`.
- Calibration: none built in. `maybe` is the only uncertainty signal.
- Metrics: `metrics/base.py` has LLM TTFT, STT and TTS TTFB, end-of-utterance delay, transcription delay, end-of-turn inference time, and `InterruptionMetrics` (detection delay, prediction time).
- CI: `.github/workflows/evals.yml` runs pytest for one example and `lk agent simulate text` for another.
- Scenario files: `examples/drive_thru/scenarios.yaml`. Each scenario has persona instructions, `agent_expectations`, tags and `userdata`. `on_simulation_end` can veto a run on hard state, for example the final order.

### LiveKit CLI (`livekit/livekit-cli`)

- `lk agent simulate text|audio`: file `cmd/lk/simulate.go`.
- It runs on LiveKit Cloud. It is not a self-hosted simulator.
- `--samples K` reports pass@k and pass^k. `--pass-rate` sets the share of samples that must pass.
- Audio mode flags: `--background-noise`, `--low-quality-microphone`, `--packet-loss`, and `--to` to call a real phone number or SIP user.
- `--persona-model` picks the model that plays the caller.
- `cmd/lk/simulate_ci.go` sets the exit code for CI. `simulate export` prints a run as JSON.
- `lk perf agent-load-test --rooms N --agent-name X`: opens N rooms with an echo speaker. File: `pkg/loadtester/agentloadtester.go`. `lk perf load-test` loads the media server with fake publishers and subscribers.

### Pipecat (`pipecat-ai/pipecat`)

- Role: the most complete self-hosted voice eval harness found.
- Code: `src/pipecat/evals/` (`script.py`, `simulation.py`, `judge.py`, `persona.py`, `results.py`, `suite.py`, `conversation_observer.py`).
- The harness connects to the bot as a real client. It plays the user side and judges what the bot does.
- Scripted scenarios: user turns, DTMF, or bot-first turns. Checks include `text_contains`, `text_excludes`, `text_matches`, function call and args, `absent:`, and an `eval:` judge criterion.
- Latency: `within_ms` budget per expectation. A `metrics` expectation can assert `ttfb` and `processing`.
- Barge-in tests: `send_after: {event: llm_started, delay_ms: 500}` interrupts the bot at a set time.
- `pause_ms:` inserts silence inside a user turn, for end-of-turn tests.
- Audio mode: user speech from Kokoro TTS, bot speech transcribed by Moonshine or Whisper. Pre-recorded clips can be played with `audio:`. Synthesised audio is cached.
- Simulations: an LLM persona with a goal. Judged metrics have `min_score`. Measured metrics are `turns`, `duration`, `words`, `latency` and `function_calls`.
- Judges: pluggable classifier factory in `evals/judges.py`. A local LLM "explainer" gives evidence for `no` and unsure verdicts, but the classifier verdict stands.
- Calibration notes in `evals/release/README.md`: small models misread short interim replies such as "Let me check on that". Older models fail homophones such as "four" heard as "for". The judge needs a `continue` verdict for partial replies.
- Flakiness: `--repeat N` gives a pass rate per bot and scenario. Failures are grouped by kind (`FAILURE_KINDS` in `results.py`), for example `timeout`, `judge_no`, `missing_function_call`.
- Outputs: `results.jsonl`, per-run logs, `conversation.json`, and a WAV recording per audio run.
- Re-judging: `pipecat eval judge` re-scores saved conversations after you change the rubric. `EvalConversationObserver` records real calls in the same format, so production calls can be judged offline.
- Text and audio versions of the same scenario share one turns file (`evals/llm-with-backend/scenarios/`).
- Turn-completion classifier eval: `evals/classifiers/`, `evals/turn-completion/`.

### Dograh (`dograh-hq/dograh`)

- Post-call QA node: `api/services/workflow/qa/` and `docs/voice-agent/qa.mdx`.
- An LLM reads the transcript and returns JSON: tags such as `DEAD_AIR`, `USER_FRUSTRATED`, `ASSISTANT_IN_LOOP`, `HEARING_ISSUES`, `USER_DETECTS_AI`, a 1-10 score, sentiment and a summary.
- `qa/metrics.py` computes call duration, turn count, average and max latency, and LLM TTFB from the event log.
- `qa/tracing.py` attaches QA to the call's Langfuse trace. There is a masking test (`tests/test_workflow_qa_masking.py`).
- `evals/stt/`: a streaming STT benchmark for diarization and key-term boosting, with short audio clips and JSON results.
- Calibration: none. The docs only advise specific prompts.

### DeepEval (`confident-ai/deepeval`)

- Role: general eval framework that now has a large voice module.
- `deepeval/voice/`: connectors for LiveKit, Pipecat, SIP, phone (Twilio), Vapi, ElevenLabs, WebSocket and WebRTC. Also floor control, turn detection, interruption schedules, background audio, keypad (DTMF) and recording.
- `deepeval/simulator/`: `ConversationSimulator` with an interrupt template. Personas can carry `InterruptionBehavior` and `OverlapBehavior`.
- `deepeval/metrics/voice/` groups:
  - timing: response latency, time to first response, delay consistency, agent interruption, user interruption, turn-taking naturalness;
  - responsiveness: silent reply, failed response, reprompt, unexpected call end, reliability;
  - audio defects: abrupt cutoff, clipping, dropout, glitch, loop, dead stream, echo, held tone;
  - audio level: background noise, loudness and its consistency, volume variance;
  - prosody: pauses, pitch, speaking rate;
  - speech quality: intelligibility, transcription accuracy, voice consistency, naturalness.
- Calibration example: `ResponseLatencyMetric` uses a 4 s default. The code comment says 4 s matched human-labelled phone calls best and 2 s flagged almost every call.
- Text metrics include conversation completeness, goal accuracy, knowledge retention, role adherence, tool correctness, hallucination, PII leakage and red-team tooling.
- CI: pytest integration.

### promptfoo (`promptfoo/promptfoo`)

- Role: YAML-driven eval matrix and red-teaming.
- `src/providers/simulatedUser.ts`: tau-style simulated user, `maxTurns` (default 10), stops on `###STOP###`.
- Providers for OpenAI Realtime and Live, TTS and transcription, and ElevenLabs agents (`src/providers/elevenlabs/agents/`).
- Strong for regression gates and red-team packs. Not a timing-accurate audio harness.

### tau2-bench (`sierra-research/tau2-bench`)

- Role: the reference benchmark for task success with tools under a simulated user.
- Reward is rule-based: final database state and required actions. Judges score speech quality separately and do not change the reward.
- Voice: `tau2 run --audio-native`, full duplex, providers OpenAI Realtime, Gemini Live, xAI and a Pipecat RTVI adapter. Files: `src/tau2/voice/`, `src/tau2/user/user_simulator_voice.py`, `src/tau2/backchannel.py`.
- `--speech-complexity control|regular` plus ablations that isolate audio effects, accents and caller behaviour.
- Six languages, including Hindi. Has a spelled-entity normaliser and an `intake` domain for capturing names and addresses exactly.
- Uses pass^k to measure consistency across repeated runs.

### LangWatch Scenario (`langwatch/scenario`)

- `UserSimulatorAgent`, `JudgeAgent`, `RedTeamAgent`, a script DSL, and pytest and vitest plugins.
- `python/scenario/voice/`: VAD, STT, TTS, interruption, audio effects, playback and recording.

### Inspect (`UKGovernmentBEIS/inspect_ai`)

- Strong eval runner, log viewer and sandboxing.
- `ContentAudio` exists as a message content type. No voice timing or duplex support found.
- Good for offline model and policy evals, not for the live call path.

### Observability platforms

- Langfuse (docs + layout): traces, sessions, scores, datasets, experiments, LLM-as-judge evaluators, annotation queues, corrections, monitors, media. MIT core; `ee/` folders are commercial.
- Phoenix (docs + layout): OTel-native tracing plus `phoenix-evals`. Elastic-2.0, so check before hosting it for others.
- Opik: tracing, evaluation, `opik.simulation.SimulatedUser`, guardrails, anonymiser. Apache-2.0.
- OpenLLMetry and OpenInference: OTel instrumentation libraries. They feed any OTel backend.
- Helicone: proxy in front of LLM APIs. Good for cost and request logs. Sees only LLM calls, not STT or TTS or turn timing.
- MLflow: tracing and GenAI evaluation, Apache-2.0.
- OTel GenAI conventions: `gen-ai-realtime.md` names realtime session start and end, `gen_ai.realtime_session.id`, and audio token counts. `gen-ai-events.md` defines `gen_ai.evaluation.result`. Metrics include time to first token and agent invoke duration. There are no standard names yet for STT, TTS, end of turn or barge-in.

### Speech metrics

- jiwer: WER, MER, WIL, CER and alignment, with composable text transforms.
- Indic WER needs care. Normalise Unicode (NFC), keep vowel signs, unify numerals, and decide how to treat code-mixed words in two scripts. Report CER next to WER for agglutinative languages.
- Picovoice speech-to-text-benchmark: word error rate and real-time factor across engines.

### Load and soak

- `lk perf agent-load-test`: N concurrent rooms with an echo speaker against a running agent.
- SIPp: SIP call flows from XML scenarios, with RTP played from pcap. Good for telephony ingress, SBC and trunk limits. GPL-2.0, used as a tool only.
- pion/webrtc: base for a custom browser-free load bot that plays recorded caller audio and measures reply delay.
- No mature open-source tool was found that runs many concurrent LLM-voiced callers and judges each one. Teams build it from a simulator plus a load bot.

## A complete voice-agent test pyramid

| Level | What it proves | Tools that exist today |
|---|---|---|
| 1. Unit | Pure policy, parsers, state machine, tool argument checks, normalisers | pytest; jiwer for normaliser tests |
| 2. Contract | Each provider adapter keeps the frame and event contract; tool schemas stay stable; webhooks are idempotent | pytest with fakes; LiveKit `mock_tools`; promptfoo assertions on JSON output |
| 3. Text simulation | Dialogue logic, tool calls and task success with no audio | LiveKit `AgentSession.run` + `RunResult.expect` + judges; `lk agent simulate text`; Pipecat scripted and simulated text scenarios; DeepEval `ConversationSimulator`; LangWatch Scenario; promptfoo `simulatedUser`; tau2-bench text mode |
| 4. Audio replay | Real STT, end of turn and barge-in on fixed recordings, timed | Pipecat `audio:` clips, `pause_ms`, `send_after`; Dograh `evals/stt`; Full-Duplex-Bench v1/v1.5 datasets; Picovoice benchmark for STT alone |
| 5. TTS-voiced simulated callers | Whole STT-LLM-TTS loop with an LLM persona speaking; noise, accents, packet loss | Pipecat audio simulations (Kokoro + Moonshine, local); `lk agent simulate audio` (LiveKit Cloud); DeepEval voice connectors and metrics; tau2-bench `--audio-native`; LangWatch Scenario voice; Full-Duplex-Bench v2 |
| 6. Load and soak | Concurrency per worker, memory growth, provider rate limits, p95 under load, hours-long stability | `lk perf agent-load-test`; `lk perf load-test`; SIPp for SIP; custom pion bot; Pipecat `--repeat` for race flakiness only |
| 7. Live canary | A new version on a small share of real or staff calls, watched against the old one | No OSS tool runs this end to end. Pieces: versioned agent config per session, OTel traces, Langfuse or Phoenix dashboards, Pipecat `EvalConversationObserver` and Dograh QA node to judge real calls, `lk agent simulate audio --to` to dial the deployed number |
| 8. Human listening review | Ground truth for judges and metrics; catches what nobody wrote a check for | Langfuse annotation queues and scores; Pipecat WAV recordings + `conversation.json`; DeepEval timelines; Dograh tags as triage |

Rules that cut across levels:

- Run every stochastic scenario K times. Gate on pass^k for safety cases and on a pass rate for the rest.
- Keep the same conversation as a text file and an audio file, as Pipecat does. Text is the fast loop. Audio is the verdict.
- Let hard state veto a judge pass (LiveKit `on_simulation_end`, tau2 database reward).
- Re-judge saved conversations when a rubric changes, instead of re-running calls.

## Metrics catalogue

### Latency stages (measure on the client clock where possible)

- End-of-utterance delay: user stops speaking to turn committed (LiveKit `end_of_utterance_delay`).
- STT final delay (LiveKit `transcription_delay`).
- LLM time to first token (LiveKit `ttft`, OTel `gen_ai.server.time_to_first_token`).
- TTS time to first byte (LiveKit and Pipecat `ttfb`).
- Voice-to-voice reply delay: user stops to first agent audio heard. The number users feel. DeepEval `ResponseLatencyMetric`, `TimeToFirstResponseMetric`.
- Tool call duration and tool share of the turn.
- Report p50, p95 and p99 per stage, plus reply delay consistency (DeepEval `ResponseDelayConsistencyMetric`).

### Turn-taking and interruption

- False barge-in rate: agent stopped by noise, a backchannel or a cough.
- Missed barge-in rate: user spoke over the agent and it kept going.
- Barge-in reaction time: user starts to agent audio stops (LiveKit `InterruptionMetrics.detection_delay`).
- Agent interrupts user: agent spoke before the user finished (DeepEval `AgentInterruptionMetric`).
- Pause handling: agent waited through a mid-sentence pause (Full-Duplex-Bench).
- Backchannel handling, overlap and side speech (Full-Duplex-Bench v1.5).
- Dead air and silent replies (Dograh `DEAD_AIR`, DeepEval `SilentReplyMetric`).
- Reprompt count (DeepEval `RepromptMetric`).

### Speech recognition

- WER and CER per segment, with a stated normaliser. Entity accuracy for names, numbers, addresses and IDs (tau2 `intake`, spelled-entity normaliser).
- Key-term recall when biasing is on (Dograh STT bench).
- Hallucinated text on silence or noise.
- Diarization error when more than one speaker is present.

### Task and conversation

- Task success from hard state (tau2 reward, LiveKit `on_simulation_end`).
- pass@k and pass^k (LiveKit CLI, tau2).
- Containment: share of calls finished without a human.
- Correct escalation: share of calls that should have gone to a human and did.
- Tool correctness and argument accuracy (DeepEval, Ragas, Pipecat `function_args_mismatch`).
- Turns and duration to success (Pipecat measured metrics).
- Loops and repeated questions (Dograh `ASSISTANT_IN_LOOP`, DeepEval loop detection).
- Unexpected call end (DeepEval).

### Faithfulness and safety

- Hallucination: claims not backed by tool results or the knowledge base (DeepEval, Ragas faithfulness).
- Claimed actions with no backing receipt. This needs a deterministic check against tool output, not a judge.
- PII leakage in speech and logs (DeepEval `PIILeakageMetric`, LiveKit `telemetry/pii.py`).
- Red-team pass rate for spoken prompt injection (promptfoo, DeepEval red team, LangWatch `RedTeamAgent`).

### Audio output quality

- Clipping, dropouts, cut-offs, loops, echo, loudness swings (DeepEval audio defect and level metrics).
- Speaking rate, pauses and pitch (DeepEval prosody).
- Intelligibility: run STT on the agent's own audio and compare with the text it meant to say.
- Pronunciation of names and terms. No OSS metric found; needs a lexicon check plus listening.

### Cost

- Cost per call and per successful call, split by STT minutes, LLM tokens (text and audio), TTS characters, telephony minutes.
- OTel `gen_ai.usage.*` covers LLM tokens, including audio tokens. STT, TTS and telephony costs need your own counters.
- Cost per eval run, since judged audio simulations are not free.

## Concepts our blueprint is missing

These are generic. Add them to Q, R, S or V.

1. **Judge calibration set.** A labelled set of calls with human verdicts. Report judge agreement (for example Cohen's kappa) before a judge can gate a release. No tool found does this for you.
2. **Three-way verdicts.** `pass`, `fail` and `unsure` (LiveKit `maybe`, Pipecat `continue` for partial replies). Unsure goes to human review, not to pass.
3. **Hard-state veto.** A judge pass never overrides a failed state check.
4. **Repeat-and-rate for races.** pass^k for safety, pass rate for the rest. Same machine conditions for all variants in a repeat run.
5. **Failure kinds.** A fixed list of machine-readable failure reasons, so failures can be counted across runs.
6. **One scenario, two modalities.** The same turns file runs as text and as audio.
7. **Re-judge without re-run.** Store conversations in a standard format and re-score them when rubrics change.
8. **Production calls in the eval format.** An observer writes live calls in the same format as simulations, so one judge path covers both.
9. **Speech-condition ablations.** Clean baseline versus noise, accent, bad mic, packet loss and impatient caller, each switched on alone, as tau2 does.
10. **Timed barge-in injection.** Interrupt at a known event plus a delay, so interruption tests are repeatable.
11. **Thresholds tied to human labels.** Set latency and silence thresholds from labelled calls, as DeepEval did for its 4 s default.
12. **Pinned eval assets.** Frozen task sets, cached TTS audio, pinned judge model and prompt version. Eval results record all of them.
13. **Local judge option.** Pipecat runs judge, caller, TTS and STT locally. That removes per-run cost and keeps transcripts in-house.
14. **Voice span names.** OTel has no standard names for STT, TTS, end of turn or barge-in. Pick names now and map them later.
15. **Load test with judging.** Concurrency tests should also sample calls for judged quality, since quality often drops before errors appear.
16. **Licence check on the eval stack.** Phoenix is Elastic-2.0, Langfuse `ee/` is commercial, SIPp is GPL. Record this in W.
17. **Eval cost budget.** Track the cost and time of each eval level and keep the fast levels fast.

## Key file paths

- `D:\NammaKural\scratch\oss\livekit_agents\livekit-agents\livekit\agents\evals\judge.py`
- `D:\NammaKural\scratch\oss\livekit_agents\livekit-agents\livekit\agents\voice\run_result.py`
- `D:\NammaKural\scratch\oss\livekit_agents\livekit-agents\livekit\agents\metrics\base.py`
- `D:\NammaKural\scratch\oss\livekit_agents\examples\drive_thru\scenarios.yaml` and `simulation.py`
- `D:\NammaKural\scratch\oss\livekit_agents\.github\workflows\evals.yml`
- `D:\NammaKural\scratch\oss\livekit_livekit-cli\cmd\lk\simulate.go`, `simulate_ci.go`, `perf.go`
- `D:\NammaKural\scratch\oss\livekit_livekit-cli\pkg\loadtester\agentloadtester.go`
- `D:\NammaKural\scratch\oss\pipecat-ai_pipecat\src\pipecat\evals\` (`script.py`, `simulation.py`, `results.py`)
- `D:\NammaKural\scratch\oss\pipecat-ai_pipecat\evals\release\README.md`
- `D:\NammaKural\scratch\oss\dograh\api\services\workflow\qa\` and `D:\NammaKural\scratch\oss\dograh\evals\stt\`
- GitHub only: `confident-ai/deepeval` `deepeval/voice/`, `deepeval/metrics/voice/`; `sierra-research/tau2-bench` `src/tau2/voice/README.md`; `promptfoo/promptfoo` `src/providers/simulatedUser.ts`; `langwatch/scenario` `python/scenario/voice/`; `open-telemetry/semantic-conventions-genai` `docs/gen-ai/gen-ai-realtime.md`.
