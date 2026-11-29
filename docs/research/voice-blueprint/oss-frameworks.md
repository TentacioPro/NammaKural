# Open-source voice-agent orchestration frameworks, read at the code level (29 Nov 2026)

Scope: what the main open-source voice-agent frameworks actually ship, by blueprint layer (A–W in `LAYERS.md`). Every claim points to a file in a shallow clone under `D:\NammaKural\scratch\oss\` (cloned 29 Nov 2026, no code run). Paths are relative to each repo root. Defaults are the values in code on that date, not in docs.

## 1. Summary table

| Repo | Stars | Licence | Last push | Language | Role in one line |
|---|---|---|---|---|---|
| `pipecat-ai/pipecat` | 17,504 | BSD-2-Clause | 2026-11-29 | Python | Frame pipeline framework; widest set of turn strategies, evals, flows and telephony serializers. |
| `pipecat-ai/pipecat-flows` | 628 | BSD-2-Clause | 2026-07-05 (archived) | Python | Deprecated. Merged into Pipecat as `pipecat.flows` from pipecat-ai 1.5.0. Read `src/pipecat/flows/` instead. |
| `livekit/agents` (v1.9.0) | 15,400 | Apache-2.0 (code); turn-detector model under the proprietary LiveKit Model License | 2026-11-29 | Python | Session/agent framework on a WebRTC SFU; strongest worker pool, dispatch, interruption and test framework. |
| `TEN-framework/ten-framework` | 11,248 | Apache-2.0 **plus Agora conditions** (no end-user-device hosting, no competing with Agora) | 2026-11-29 | C/C++/Rust runtime, Go server, Python/Go/Node extensions | Graph runtime of extensions passing `cmd`/`data`/`audio_frame`/`video_frame`; 130+ vendor extensions; TEN VAD and TEN Turn Detection. |
| `vocodedev/vocode-core` | 3,808 | MIT | 2024-11-15 (stale 2 years) | Python | Older streaming-conversation library; useful only as a reference for backchannel rules and actions. Do not build on it. |
| `huggingface/speech-to-speech` (added) | 13,814 | Apache-2.0 | 2026-11-28 | Python | Local cascade (VAD → STT → LLM → TTS) with an OpenAI-Realtime-compatible server, Smart Turn, AEC, speculative turns, evals. |
| `gradio-app/fastrtc` (added) | 4,641 | MIT | 2026-10-21 | Python backend + JS | Thin WebRTC/WebSocket/phone transport for a Python function; pause detection and stop-words. Not a full orchestrator. |

Checked and skipped: `bolna-ai/bolna` (838 stars, under the 1,000 bar), `livekit/agents-js` (978), `rapidaai/voice-ai` (761), `fixie-ai/ultravox` (a model, not a framework; last push Dec 2025), `dograh-hq/dograh` (6,287, a platform built on Pipecat; covered in `docs/research/2026-11-29-reuse-ten-dograh.md`). `pipecat-ai/smart-turn` (1,690, BSD-2) is a turn model, not a framework, but is cited below because Pipecat and speech-to-speech use it.

## 2. Findings by layer

### A. Product and conversation design
- **Pipecat Flows** (`src/pipecat/flows/manager.py`, `types.py`): nodes with `role_messages`, `task_messages`, `functions`, `pre_actions`/`post_actions`. Built-in actions `tts_say` and `end_conversation`. `global_functions` are offered at every node. Context strategy per node: `APPEND` (default), `RESET`, `RESET_WITH_SUMMARY` (deprecated). JSON schema at `flows/flow_config.schema.json`. BSD-2, reusable.
- **LiveKit** `livekit-agents/livekit/agents/beta/workflows/`: prebuilt `AgentTask`s for collecting a name, phone number, email, address, date of birth, credit card, DTMF input, plus `task_group.py` and `warm_transfer.py`. `phone_number.py` turns on read-back confirmation **by default when the input was audio** (`_confirmation_required` returns `modality == "audio"`). Apache-2.0.
- **Vocode** `vocode/streaming/models/agent.py`: `initial_message`, `end_conversation_on_goodbye=False`, `allowed_idle_time_seconds=None`, `num_check_human_present_times=0`. Simple, but shows the common knobs.
- None of them ship persona, scope or repair-strategy guidance. That stays our design work.

### B. Client endpoints and SDKs
- **Pipecat** RTVI protocol (`src/pipecat/processors/frameworks/rtvi/`, AsyncAPI specs 2.3.0 and 2.4.0): typed client↔bot messages, including user and bot transcripts and backchannel events. Client SDKs live in separate repos (e.g. `pipecat-client-web`).
- **LiveKit**: client SDKs are separate repos; `voice/room_io/types.py` sets `close_on_disconnect=True`, `delete_room_on_close=False`, `participant_kinds` filter.
- **fastrtc** `backend/fastrtc/stream.py`: one `Stream` object mounts `/webrtc/offer`, `/websocket/offer`, `/telephone/handler`, `/telephone/incoming` on FastAPI. `concurrency_limit="default"` maps to **1** connection; `time_limit=None`.
- **TEN**: web playground (`ai_agents/playground`) and an ESP32 client (`ai_agents/esp32-client`). The licence forbids hosting TEN itself on end-user devices.

### C. Media transport and telephony
- **Pipecat serializers** (`src/pipecat/serializers/`): Twilio, Telnyx, Plivo, Vonage, Exotel, Genesys, Jambonz, protobuf. Exotel matters for Indian telephony.
- **Pipecat SIP transport** (`src/pipecat/transports/sip/transport.py`, `connection.py`): registers to a SIP server or trunk, inbound and outbound calls, DTMF, `transfer(uri)` via SIP REFER. Default receive jitter buffer `("fixed", (40, 60))` ms. Event names copy Daily's dial-in/dial-out API so transports swap.
- **Pipecat Daily transport**: `sip_call_transfer`, `sip_refer` (`transports/daily/transport.py`).
- **Pipecat DTMF** `processors/aggregators/dtmf_aggregator.py`: flush after `timeout=2.0` s or on `#`; prefixes text with `"DTMF: "` so the LLM sees keypad input.
- **LiveKit**: SIP through the LiveKit SIP service (separate repo). `beta/tools/send_dtmf.py`, `beta/tools/end_call.py`. Answering-machine detection in `voice/amd/` (`detector.py`: `idle_timeout=10.0`, `voicemail_idle_timeout=10.0`, `timeout=60.0`, `_MACHINE_SILENCE_THRESHOLD=1.5` s). IVR navigation in `voice/ivr/ivr_activity.py`, enabled by `AgentSession(ivr_detection=False)` default.
- **TEN**: examples for SIP via Plivo, Telnyx and Twilio (`ai_agents/agents/examples/voice-assistant-sip-*`). Default media path is Agora RTC.
- **Vocode** `vocode/streaming/telephony/`: Twilio and Vonage clients, outbound calls, Zoom dial-in, Redis config manager for call state across servers. Stale.

### D. Audio front end
- **Pipecat VAD** `src/pipecat/audio/vad/vad_analyzer.py`: `confidence=0.7`, `start_secs=0.2`, `stop_secs=0.2`, `min_volume=0.6`. Backends: Silero, Krisp VIVA, AIC Quail.
- **Pipecat filters** `audio/filters/`: RNNoise, Koala, Krisp VIVA, AIC. Resamplers: soxr, sinc, resampy (`audio/resamplers/`).
- **LiveKit Silero** `livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py`: `min_speech_duration=0.05`, `min_silence_duration=0.55`, `prefix_padding_duration=0.5`, `max_buffered_speech=60.0`, `activation_threshold=0.5`, update every 32 ms. `AgentSession` has `aec_warmup_duration` (default 3.0 s, `_DEFAULT_AEC_WARMUP_DURATION`) during which the agent's own echo cannot interrupt it.
- **TEN VAD** `ai_agents/agents/ten_packages/extension/ten_vad_python/config.py`: `prefix_padding_ms=120`, `silence_duration_ms=1000`, `vad_threshold=0.5`, `hop_size_ms=16`.
- **speech-to-speech** `src/speech_to_speech/arguments_classes/vad_arguments.py`: `thresh=0.6`, `min_silence_ms=64`, `min_speech_ms=384`, `min_speech_continuation_ms=192`, `confident_thresh=0.9`, `barge_in_ms=0`. Has its own AEC (`api/openai_realtime/echo_canceller.py`, 10 ms frames) and streaming diarization (`diarization/streaming.py`).
- **fastrtc** `backend/fastrtc/pause_detection/silero.py`: `threshold=0.5`, `min_speech_duration_ms=250`, `min_silence_duration_ms=2000`. `reply_on_pause.py`: `audio_chunk_duration=0.6`, `started_talking_threshold=0.2`, `speech_threshold=0.1`.

### E. Turn-taking and interruption
This is where the frameworks differ most.

- **LiveKit** `livekit-agents/livekit/agents/voice/turn.py` (one place for all defaults):
  - Endpointing: `mode="fixed"`, `min_delay=0.5`, `max_delay=3.0`, `alpha=0.9` (EMA when `mode="dynamic"`). With a streaming STT that does its own endpointing: `min_delay=0.3`, `max_delay=2.5`.
  - Interruption: `enabled=True`, `mode` auto (`"adaptive"` ML detector or `"vad"`), `min_duration=0.5` s, `min_words=0`, `discard_audio_if_uninterruptible=True`.
  - **False-interruption recovery**: `false_interruption_timeout=2.0` s of silence after an interruption marks it false; `resume_false_interruption=True` resumes the agent's speech.
  - **Backchannels**: `backchannel_boundary=(1.0, 1.0)` s. Near the start and end of each agent turn, overlap that the adaptive detector calls a backchannel is suppressed.
  - **Preemptive generation**: `enabled=True`, `preemptive_tts=False`, `max_speech_duration=10.0` s, `max_retries=3` per turn.
  - **User turn limit** (user talks a long time and the agent never answers): `max_words=None`, `max_duration=None` (off).
  - `agent_session.py`: `user_away_timeout=15.0` s, `min_consecutive_speech_delay=0.0`, `max_tool_steps=3`.
  - Semantic turn model: `livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py` uses the last `MAX_HISTORY_TURNS=6` turns and `MAX_HISTORY_TOKENS=128`, with a per-language `unlikely_threshold` from `languages.json`. **The model is under `MODEL_LICENSE`: free to use, but only with LiveKit Agents.**
  - Long-step filler speech: `voice/filler_scheduler.py`.
- **Pipecat** `src/pipecat/turns/`:
  - Start and stop are lists of pluggable strategies. Default start: `[VADUserTurnStartStrategy, TranscriptionUserTurnStartStrategy]` (the second catches speech VAD missed). Default stop: `[TurnAnalyzerUserTurnStopStrategy(LocalSmartTurnAnalyzerV3)]` (`user_turn_strategies.py`). `start_mode=FIRST`, `stop_mode=ALL`.
  - Stop strategies: `SpeechTimeoutUserTurnStopStrategy` (`user_speech_timeout=0.6`, plus an STT P99 timer read from the STT's metadata), `ClassifierUserTurnStopStrategy` (`short_timeout=5.0`, `long_timeout=10.0`, `classification_timeout=1.0`), `EagerUserTurnStopStrategy` (speculative, `speculation_timeout=5.0`), `LLMTurnCompletionUserTurnStopStrategy` (the LLM decides), external stop (`timeout=0.5`).
  - Smart Turn v3 (`audio/turn/smart_turn/base_smart_turn.py`): `stop_secs=3`, `pre_speech_ms=500`, `max_duration_secs=8`. Model from `pipecat-ai/smart-turn`, BSD-2, usable anywhere.
  - **Min words to interrupt**: `turns/user_start/min_words_user_turn_start_strategy.py` (`min_words` required, `use_interim=True`). While the bot speaks it needs `min_words`; otherwise one word starts a turn.
  - **Wake phrase**: `wake_phrase_user_turn_start_strategy.py` (`timeout=10.0`).
  - **User mute strategies** (`turns/user_mute/`): always, first speech, mute until the first bot turn completes, **mute during function calls**.
  - **Empty-turn recovery** (`turns/empty_user_turn.py`): when a turn ends with no transcript after interrupting the bot, the LLM is told its reply was cut off and asks the user to repeat. `max_consecutive_recoveries=1`; idle empty turns are ignored by default.
  - **Backchannels**: `UserBackchannelFrame` (`frames/frames.py`) is pushed instead of a transcription, so the bot keeps talking and "mhm" stays out of the LLM context. Producer today is the Krisp VIVA strategy and tone classifiers (`classifiers/tone/`).
  - **Idle**: `turns/user_idle_controller.py` (`user_idle_timeout=0`, i.e. off).
  - **Wait reassurance**: `turns/wait_reassurance/llm_extension.py` makes the LLM say a short "still working" line while background work runs, or answer with a silent mark `∅`.
- **TEN** `ten_turn_detection/config.py`: an LLM-style classifier served at `http://localhost:8000/v1`, `temperature=0.1`, `top_p=0.1`, `force_threshold_ms=5000` (force end of turn after 5 s of "unfinished"). Interruption in the sample controller (`examples/voice-assistant/tenapp/ten_packages/extension/main_python/extension.py` `_on_asr_result`) is crude: interrupt if the ASR result is final **or longer than 2 characters**, then flush LLM, TTS and RTC.
- **Vocode** `vocode/streaming/streaming_conversation.py`: while the bot speaks, an utterance of `<=3` words (`LOW_INTERRUPT_SENSITIVITY_BACKCHANNEL_UTTERANCE_LENGTH_THRESHOLD`) or matching `BACKCHANNEL_PATTERNS` (`m+-?hm+`, `oh+`, ...) is treated as a backchannel; `interrupt_sensitivity="low"` default; `min_interrupt_confidence` gate. Bot-side backchannels after questions (`agent/base_agent.py` `POST_QUESTION_BACKCHANNELS`, `use_backchannels=False`, `backchannel_probability=0.7`).
- **speech-to-speech** `pipeline/speculative_turns.py`: phases `LISTENING → SOFT_ENDED → ANSWERING → CLOSED`; Smart Turn on by default (`smart_turn_threshold=0.5`, `smart_turn_max_wait_ms=2000`).
- **fastrtc** `reply_on_pause.py`: `can_interrupt=True`; `reply_on_stopwords.py` for wake/stop words.

### F. Speech recognition
- **LiveKit**: `stt_context_options` and `keyterms_options` on `AgentSession`; `voice/keyterm_detection.py`. STT fallback adapter (`tests/test_stt_fallback.py`). `transcription_timeout=None`, `use_tts_aligned_transcript` option.
- **Pipecat**: STT services publish an `STTMetadataFrame` with their P99 latency, which turn-stop strategies use as a timer (`speech_timeout_user_turn_stop_strategy.py`). `TranscriptionFinalizedFrame` short-circuits waiting.
- **TEN**: each ASR extension owns a reconnect manager (e.g. `deepgram_asr_python/reconnect_manager.py`: `base_delay=0.5` s, `max_delay=4.0` s exponential backoff) and a `finalize_mode`. Vendors include Sarvam, Soniox, Speechmatics, Gladia.
- **speech-to-speech**: language detection in `pipeline/language_detection.py`; many local STT backends.
- No framework measures WER per segment or flags hallucination on silence. Our job.

### G. Understanding and dialogue state
- **Pipecat Flows** (above) and **LiveKit `AgentTask` / agent handoff** (`voice/agent.py`, `beta/workflows/task_group.py`) are the only state-machine tools. Both are LLM-driven: transitions happen when the LLM calls a function.
- LiveKit `userdata` on `AgentSession` holds typed per-session state.
- Nobody does deterministic slot validation for you beyond the workflow tasks.

### H. LLM and reasoning
- **Context summarization** (Pipecat `utils/context/llm_context_summarization.py`): auto trigger at `max_context_tokens=8000` or `max_unsummarized_messages=20`; target `6000` tokens; keep `min_messages_after_summary=4`; `summarization_timeout=120.0` s.
- **Fast front LLM + backend worker** (Pipecat `pipeline/llm_with_backend/`, alpha): a light conversational LLM delegates heavy work to a backend LLM worker. `predictive_delegation.py` races a yes/no classifier against the frontend and cancels the frontend inference when the classifier says "needs backend".
- **LLM switching / failover**: Pipecat `pipeline/llm_switcher.py`, `pipeline/service_switcher.py` (`ServiceSwitcherStrategyFailover` switches only on fatal errors). LiveKit `llm/fallback_adapter.py`: `attempt_timeout=5.0`, `max_retry_per_llm=0`, `retry_interval=0.5`, `retry_on_chunk_sent=False`, `sticky=False`; also TTS, STT and realtime fallback adapters.
- LiveKit node overrides (`voice/agent.py`): `stt_node`, `llm_node`, `transcription_node`, `tts_node`, and `on_user_turn_completed` let you inspect or rewrite each stage.
- Vocode defaults: `temperature=1.0`, `max_tokens=256`.

### I. Tools, actions and integrations
- **Pipecat** `services/llm_service.py`: `run_in_parallel=True`, `group_parallel_tools=True` (LLM runs once after the batch), `function_call_timeout_secs=None` globally, per-tool `timeout_secs`. `cancel_on_interruption=False` makes a tool **async**: the conversation continues while it runs. `cancellable_by_llm=True` adds a `cancel_<name>` tool (`utils/async_tool_cancellation.py`). Async results go back as structured messages: started, intermediate, final, cancelled (`processors/aggregators/async_tool_messages.py`).
- **LiveKit** `voice/tool_executor.py`: async tools with `ctx.update()`, and default templates for duplicate-call rejection/confirmation and coalesced replies. `max_tool_steps=3`. MCP servers via `llm/mcp.py`; `beta/toolsets/tool_search.py` for large tool sets.
- **TEN**: `mcp_client_python` extension; tools register at runtime (`ToolRegisterEvent`).
- **Vocode** `streaming/action/`: transfer call, DTMF, end conversation, external HTTP action, wait.
- **No framework gives idempotency keys or side-effect confirmation for tools.** Pipecat's `FunctionCallUserMuteStrategy` and LiveKit's audio confirmation in workflows are the nearest.

### J. Knowledge and memory
- Not core in Pipecat or LiveKit. TEN ships memory examples (`examples/voice-assistant-with-memU`, `-PowerMem`, `-EverMemOS`, `memory-memos-example`) and a RAG extension (`oceanbase_powerrag_python`). Vocode had a vector DB config. Treat as integration, not framework.

### K. Speech synthesis
- **Pipecat text normalization before TTS** (`src/pipecat/utils/text/transforms/`): acronyms, currency, dates, email, numbers, percentages, phone, units, pronunciations, replacements, strip markdown; bundled by `voice_formatter.py`. Markdown filter in `utils/text/markdown_text_filter.py`. English-centred; the structure is the reusable part.
- **Pipecat TTS service** (`services/tts_service.py`): sentence aggregation, `text_transforms`, `text_filters`, `skip_text_types`, `stop_frame_timeout_s=3.0`, `silence_time_s=2.0`, `max_consecutive_zero_audio_contexts=3` (detect a dead TTS), `reconnect_on_error=True`, `reuse_context_id_within_turn=True` for websocket TTS.
- **LiveKit**: `DEFAULT_TTS_TEXT_TRANSFORMS = ["filter_markdown", "filter_emoji"]` (`voice/agent_session.py`). TTS-aligned transcripts.
- **Eval caching TTS**: Pipecat `evals/tts.py` `CachingTTSService` caches audio so simulated runs are cheap and repeatable.
- **TEN** `integration_tests/tts_guarder/tests/`: conformance tests every TTS extension must pass: flush, append-and-interrupt, empty text, corner input, TTFB (`PROVIDER_TTFB.md`), subtitle timing.
- speech-to-speech: Persian normalization (`TTS/persian_normalization.py`) shows a per-language normalizer pattern.

### L. Orchestration runtime and session
- **Pipecat frame model** (`src/pipecat/frames/frames.py`): `SystemFrame` (immediate, not cancelled by interruptions: `InterruptionFrame`, `CancelFrame`, `InputDTMFFrame`), `DataFrame` and `ControlFrame` (ordered, dropped on interruption; `EndFrame` flushes then stops). Frames can set `interruptible=False`.
- **Pipecat worker** (`src/pipecat/pipeline/worker.py`; `PipelineTask` is deprecated from 1.3.0): `idle_timeout_secs=300`, `cancel_on_idle_timeout=True`, `cancel_timeout_secs=20.0`, `setup_timeout_secs=20.0`, `start_timeout_secs=20.0`, heartbeats off by default (`heartbeats_period_secs=1.0`, `heartbeats_monitor_secs=10.0`), `check_dangling_tasks=True`. `workers/runner.py` `WorkerRunner` runs several workers on a shared bus (`src/pipecat/bus/`).
- **LiveKit session** (`voice/agent_session.py`, `agent_activity.py`, `speech_handle.py`): every utterance is a `SpeechHandle` with its own `allow_interruptions`; `session_close_transcript_timeout=2.0`. `voice/remote_session.py` `_SHUTDOWN_DRAIN_TIMEOUT=3.0`.
- **LiveKit worker pool** (`livekit-agents/livekit/agents/worker.py` `ServerOptions`): one process per job (`multiprocessing_context` spawn/forkserver), `num_idle_processes` = min(CPU count, 4) prewarmed in production, `load_threshold=0.7` in production (off in dev), default load = CPU sampled every 0.5 s, `job_memory_warn_mb=1000`, `job_memory_limit_mb=0` (off), `initialize_process_timeout=10.0`, `shutdown_process_timeout=10.0`, `drain_timeout=3600` s, `max_retry=16` for server connection, port 8081 in production. `agent_name` set → explicit dispatch only. `cli/cli.py` keeps exit escalation at `3.0` s, "well under the ~30 s SIGTERM→SIGKILL budget".
- **TEN** graph runtime (`core/include/ten_runtime/msg/`: `cmd`, `cmd_result`, `data`, `audio_frame`, `video_frame`); graphs in `property.json`. Go session server (`ai_agents/server/internal/http_server.go`): `/start`, `/stop`, `/ping`, `/list`, `/graphs`, `/health`. **One OS process per session** (`worker_linux.go` runs `tman run start` in its own process group, SIGKILL after timeout). `WORKERS_MAX` caps sessions; default quit timeout 60 s unless the client pings (`worker_common.go`).
- **speech-to-speech** `pipeline/cancel_scope.py`: one **generation counter** per session; threads compare the counter to drop stale LLM/TTS output.
- **fastrtc**: no session model beyond the connection; `concurrency_limit=1` by default.
- **Reconnect / resume after disconnect**: none of them resumes a voice session on a new connection by default. LiveKit closes on participant disconnect (`close_on_disconnect=True`); Pipecat idle-cancels; TEN waits for pings.

### M. Latency engineering
- **Pipecat** `observers/user_bot_latency_observer.py`: user-stopped-speaking → bot-started-speaking, with a breakdown per service (TTFB, text aggregation) and named gaps nobody measures. Also `observers/startup_timing_observer.py`, `turn_tracking_observer.py`.
- **LiveKit** `metrics/base.py`: `LLMMetrics.ttft`, `TTSMetrics.ttfb`, `EOUMetrics.end_of_utterance_delay` and `transcription_delay`, `EOTInferenceMetrics`, `InterruptionMetrics.num_interruptions`. Preemptive generation is its speculative-work lever.
- **speech-to-speech** `pipeline/turn_latency.py`: per-turn tracker with status `completed | cancelled | failed | incomplete`.
- **TEN** `integration_tests/tts_http_timing/` and the TTS guarder TTFB tests.
- All measure on the server clock. None measures mouth-to-ear on the client. Our blueprint must add that.

### N. Safety, guardrails and abuse
- **No framework ships content guardrails, prompt-injection checks or emergency escalation.** A grep for guardrail/moderation finds only vendor error handling.
- What exists: LiveKit `safety_judge()` in evals (`evals/judge.py`), LiveKit `on_user_turn_completed` and `llm_node`/`tts_node` overrides as insertion points, Pipecat `FrameFilter`/`FunctionFilter` (`processors/filters/`) as insertion points, Pipecat `utils/security/ssrf.py` and `allowed_origins.py`, LiveKit `user_turn_limit` (off by default).

### O. Security, identity, privacy and compliance
- **Pipecat** `utils/security/redaction.py`: masks API keys, auth headers, URL passwords and JWTs in logs and errors. Secrets only, not user PII.
- **LiveKit** `telemetry/pii.py`: redacts exception attributes in traces. Recording options (`voice/agent_session.py` `RecordingOptions`): **`record=True` by default** turns on audio, traces, logs and transcript upload (`_RECORDING_ALL_ON`), with `redaction=False` unless the project setting enables it. A privacy-first deployment must set `record=False` or granular options explicitly.
- TEN extensions use `ten_ai_base.utils.encrypt` for logging config secrets (package not in the repo tree).
- No consent/disclosure prompts, retention jobs, or caller verification in any framework.

### P. Data platform
- LiveKit session report (`voice/report.py`) and recorder IO (`voice/recorder_io/`). TEN `conversation_recorder` extension and per-request audio dumps in tests (`test_dump_each_request_id.py`). Pipecat audio buffer processors and transcript events. None defines a durable event schema or retention.

### Q. Evaluation and testing
- **LiveKit test framework** (`voice/run_result.py`, `testing.py`): run a turn in text mode, then assert `result.expect.next_event(type="function_call" | "message" | "agent_handoff")`, `skip_next_event_if`, and `.judge(llm, intent=...)` for LLM-graded intent. `fake_job_context()` runs an agent without a worker. Built-in judges (`evals/judge.py`): `task_completion`, `handoff`, `accuracy`, `tool_use`, `safety`, `relevancy`, `coherence`, `conciseness`; `evals/evaluation.py` `JudgeGroup`. `simulation.py` defines `Scenario`/`ScenarioGroup`/`SimulationRun` (dispatch via LiveKit Cloud). Fault injection with **toxiproxy** in `tests/` (`toxic_proxy.py`, `Dockerfile.toxiproxy`) plus fallback tests for LLM, STT, TTS, realtime.
- **Pipecat evals** (`src/pipecat/evals/`, run with `pipecat eval run` / `pipecat eval suite`): YAML scenarios of three kinds: **scripted** (`turns:` with expected events per turn), **simulated** (`persona:` LLM caller with an `end_call` tool, then a judge), **rubric** (`success:` only, to judge a real production call). Judges are classifiers returning option probabilities (`evals/judge.py`). `CachingTTSService` voices the persona. Safe YAML loader keeps DTMF `012` as digits.
- **TEN guarder suites** (`ai_agents/agents/integration_tests/asr_guarder`, `tts_guarder`): provider conformance tests (finalize, reconnection, long streams, multi-language, vendor errors, metrics, TTFB, flush, interrupt).
- **speech-to-speech** `evals/tool_conversations/` (fake speech, tool scenarios) and `evals/big_bench_audio/`.

### R. Observability and analytics
- **Pipecat** OpenTelemetry: `utils/tracing/setup.py`, `turn_trace_observer.py` (one span per turn), `service_decorators.py`; `enable_tracing=False`, `enable_turn_tracking=True`, `enable_metrics=False`, `enable_usage_metrics=False` by default.
- **LiveKit** `telemetry/traces.py`: OTLP HTTP exporters for traces, logs and metrics; `set_tracer_provider()`; `telemetry/gen_ai.py` (GenAI semantic conventions), `loop_monitor.py` (event-loop stalls), `metrics/usage_collector.py` (usage per session).
- **TEN** Rust service hub (`core/src/ten_rust/src/service_hub/telemetry/`): Prometheus `/metrics` locally or OTLP push; falls back to local if OTLP is misconfigured.
- **Vocode**: Sentry spans for synthesis TTFT (`streaming_conversation.py`).

### S. Operator studio and release management
- TEN has a visual graph designer (TMAN Designer in `core/src/ten_manager`) and playground. Pipecat Flows has a JSON schema usable by an editor. LiveKit's builder is cloud-only. No versioning, approval or rollback in any open-source repo.

### T. Human in the loop and handoff
- **LiveKit** `beta/workflows/warm_transfer.py` `WarmTransferTask`: dials a human over SIP (`sip_call_to`, trunk or custom `sip_connection`), plays `hold_audio` to the caller, briefs the human with a summary, sends `dtmf` with `w` = 0.5 s pause, `ringing_timeout`, then bridges. Best open warm-transfer implementation found.
- **Pipecat**: cold transfer via SIP REFER (`transports/sip/connection.py` `transfer`, Daily `sip_refer`/`sip_call_transfer`). No warm-transfer recipe in core.
- **Vocode** `streaming/action/transfer_call.py`: cold transfer; records "did not transfer because user interrupted".
- None ships review queues, agent assist or supervisor takeover.

### U. Platform infrastructure
- LiveKit: load-based worker registration (`load_threshold=0.7`) is the autoscaling signal; prewarmed idle processes; Kubernetes Helm chart in a separate repo (`livekit-helm`). TEN: Docker and docker-compose in `ai_agents/`, `WORKERS_MAX` env. Pipecat: `runner/` for Daily, LiveKit, SIP, Vonage, MoQ; deployment is up to you. No multi-tenancy, quotas or billing anywhere.

### V. Reliability and operations
- Fallback adapters (LiveKit), service switcher failover (Pipecat), per-vendor reconnect with backoff (TEN), `max_consecutive_zero_audio_contexts=3` dead-TTS detection (Pipecat), heartbeats and dangling-task checks (Pipecat), event-loop monitor and exit watchdog (LiveKit), toxiproxy chaos tests (LiveKit). No circuit breakers across sessions, no runbooks.

### W. Developer experience and governance
- All three active frameworks ship `AGENTS.md`/`CLAUDE.md` for coding agents. Pipecat's wait-reassurance module says prompt wording changes must be re-checked with a tuning script and results recorded (`turns/wait_reassurance/llm_extension.py` header) — prompts treated as tested assets.
- **Licence traps**: LiveKit turn-detector model is LiveKit-only (`MODEL_LICENSE`). TEN code carries Agora conditions (no device hosting, no competing platform). Vocode is MIT but stale. Pipecat (BSD-2) and Smart Turn (BSD-2) are the least restricted.

## 3. What a production team gets for free vs must still build

**Free (pick Pipecat or LiveKit and you have these):**
- Streaming STT → LLM → TTS pipeline with cancellation on barge-in.
- VAD, semantic end-of-turn, min-words and min-duration interruption, false-interruption resume (LiveKit), backchannel suppression (LiveKit, Pipecat frame), mute during tool calls (Pipecat), empty-turn recovery (Pipecat).
- Parallel and async tool calls with timeouts and LLM-cancellable tools; MCP clients.
- Context summarization (Pipecat), LLM/STT/TTS fallback and failover.
- Telephony adapters (Twilio, Plivo, Exotel, Telnyx, Vonage, SIP), DTMF, cold transfer; warm transfer and voicemail/IVR detection (LiveKit).
- Worker processes, prewarm, load-based dispatch, drain on SIGTERM (LiveKit); idle and setup timeouts (Pipecat).
- OTel traces per turn, TTFB/TTFT/EOU metrics, latency breakdown observer.
- Text-mode agent tests with event assertions and LLM judges (LiveKit); scripted, simulated-persona and rubric evals (Pipecat); provider conformance suites (TEN).

**Must still build:**
- Content guardrails, prompt-injection defence, emergency escalation, output check before speech.
- Deterministic confirmation and consent gates before side effects; tool idempotency and receipts.
- PII redaction of transcripts and audio (only secrets are redacted), consent disclosure, retention and deletion jobs. Turn off LiveKit's default `record=True` if not wanted.
- Session resume after a dropped connection (none resume a conversation).
- Client-clock (mouth-to-ear) latency, p95/p99 SLOs and alerts.
- Non-English text normalization for TTS (Pipecat transforms are English-centred) and code-switched STT evaluation (WER per segment).
- Durable event schema, data platform, labelling loop.
- Operator studio with versions, approvals, rollback; multi-tenancy, quotas, billing.
- Human review queues, agent assist, supervisor takeover.

## 4. Concepts this suggests our blueprint is missing (generic)

1. **Frame priority classes.** Separate "system" signals that bypass queues and survive interruption from ordered data that interruption drops (Pipecat). Add to L.
2. **Per-utterance interruptibility.** Each queued utterance carries its own "can be interrupted" flag and a handle to await or cancel it (LiveKit `SpeechHandle`). Add to E/L.
3. **False-interruption timeout and resume.** Silence after a barge-in turns it into a non-event and the agent resumes. Add to E with a default (LiveKit 2.0 s).
4. **Backchannel boundary windows.** Ignore acknowledgements in the first and last second of an agent turn. Add to E.
5. **Empty-turn recovery.** VAD fired but no transcript: ask to repeat, at most N times in a row. Add to E/A.
6. **Echo warm-up window.** Block self-interruption for the first seconds while AEC converges (LiveKit 3.0 s). Add to D.
7. **User-mute policies.** Mute user input during tool calls or until the greeting finishes. Add to E.
8. **User turn limit.** Detect a user talking a long time with no agent reply. Add to E/N.
9. **STT-latency-aware endpointing.** End-of-turn timers that use the STT provider's measured P99. Add to E/F.
10. **Speculative (preemptive) generation with a retry cap and a max-utterance limit.** Add to M.
11. **Fast frontend LLM + backend worker with predictive delegation and "still working" reassurance.** Add to H/I.
12. **Async tool lifecycle messages** (started, intermediate, final, cancelled) and **LLM-cancellable tools.** Add to I.
13. **Provider conformance suites** every STT/TTS adapter must pass (flush, interrupt, reconnect, long stream, TTFB). Add to Q/V.
14. **Three eval shapes**: scripted turns with event assertions, simulated persona callers, and rubric-only judging of real production calls. Add to Q.
15. **Network fault injection** (toxiproxy) in CI. Add to V/Q.
16. **Dead-provider detection** (N consecutive zero-audio TTS contexts) and **heartbeat/dangling-task checks.** Add to V.
17. **Generation counter for cancellation** across threads, so stale output is dropped without timing games (speech-to-speech). Add to L.
18. **Process-per-session isolation with memory caps and prewarmed idle processes; load-threshold dispatch; drain budget under the orchestrator's SIGKILL window.** Add to L/U.
19. **Default-on recording as a risk.** Blueprint should require an explicit, reviewed recording/telemetry setting per deployment. Add to O.
20. **Model licence as a separate check from code licence.** Add to W.
21. **Answering-machine and IVR detection** for outbound calls. Add to C.
22. **Audio-modality confirmation by default** for collected entities (read back phone numbers, emails when input was speech). Add to A/G.
