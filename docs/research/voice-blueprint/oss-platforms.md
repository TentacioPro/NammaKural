# Open-source voice agent platforms: what they ship, layer by layer (29 Nov 2026)

Scope: self-hostable, full-product voice agent platforms (Vapi/Retell alternatives), plus two speech-model projects and OpenAI's reference agents. Layer IDs A–W follow `LAYERS.md`.

Method: repo facts from `gh api repos/...` on 29 Nov 2026. Each repo was shallow-cloned into `D:\NammaKural\scratch\oss\` and read only. No code was run, nothing was installed, and no models were downloaded. File paths below are relative to each repo root. "Not found" means a grep and a read of the obvious folders found nothing. It does not prove the feature is absent.

GitHub search got rate-limited after four queries. The extra platforms below come from the searches that did run.

## 1. Summary table

| Repo | Stars | Licence | Last push | Stack | Role |
|---|---|---|---|---|---|
| dograh-hq/dograh | 6,287 | BSD-2-Clause | 2026-11-28 | Python FastAPI, a Pipecat fork, Next.js UI, Postgres, Redis, ARQ, MinIO/S3, coturn | The most complete self-hosted Vapi/Retell alternative: graph builder, versions, campaigns, telephony, QA, billing |
| bolna-ai/bolna | 838 | MIT | 2026-11-28 | Python, Redis, LiteLLM, Twilio/Plivo/Exotel/Vobiz/FreeSWITCH | Indian. The open part is the orchestration engine only; the dashboard and API are hosted and closed. Under 1,000 stars, but covered because it was named |
| kyutai-labs/unmute | 1,562 | MIT (code) | 2026-09-09 | Python backend, Next.js, Kyutai STT/TTS on `moshi-server`, vLLM, Traefik, Docker Swarm | Low-latency cascade (STT, text LLM, TTS) with semantic pause prediction. Web only, no telephony |
| kyutai-labs/moshi | 11,615 | Apache-2.0 (code) | 2026-09-09 | PyTorch, MLX, Rust | Full-duplex speech-to-speech model. Not cloned; noted only for context |
| fixie-ai/ultravox | 4,588 | MIT (code) | 2025-12-12 | PyTorch, HF Transformers, vLLM | Speech LLM: an audio projector on Llama/Gemma/Mistral, so there is no separate ASR stage. A model, not a platform. Last push is 2025 |
| openai/openai-realtime-agents | 7,023 | MIT | 2026-01-07 | Next.js, `@openai/agents/realtime` | Reference demos: handoffs, chat-supervisor, output guardrail |
| openai/openai-agents-python | 30,924 | MIT | 2026-11-29 | Python SDK (`voice/`, `realtime/`) | SDK primitives: realtime sessions, guardrails, tool approval, scripted test transports, Twilio/SIP examples |
| hkjarral/AVA-AI-Voice-Agent-for-Asterisk | 1,284 | MIT | 2026-11-28 | Python, Asterisk ARI/AudioSocket/RTP, SQLite, React admin UI, Docker | Asterisk/FreePBX-native agent with outbound dialer, AMD, transfers, ViciDial |
| PatterAI/Patter | 1,088 | MIT | 2026-11-04 | Python + TypeScript SDK, Twilio/Telnyx/Plivo, Vite dashboard | "Phone number in four lines" SDK, with evals, pricing, fallback LLM and a local dashboard |

Skipped:
- microsoft/call-center-ai (6,704 stars): archived.
- rapidaai/voice-ai (761 stars, Go, licence NOASSERTION): under 1,000 stars and the licence is unclear.
- TEN framework and Pipecat: frameworks, not platforms. They are covered in `docs/research/2026-11-29-reuse-ten-dograh.md` and in other blueprint files.

Indian projects:
- **Bolna** is Indian.
- **Dograh**'s copyright holder is "Zansat Technologies Private Limited". It ships Exotel, Vobiz and Sarvam adapters.
- COSS-India/VoicEra (318 stars) is under the 500-star bar.

## 2. Per layer: what each platform does

`dg` = Dograh, `bo` = Bolna, `um` = Unmute, `uv` = Ultravox, `ora` = openai-realtime-agents, `oap` = openai-agents-python, `ava` = AVA, `pt` = Patter.

### A. Product and conversation design
- dg `api/services/voice_prompting_guide/topics/` (`call_flow_design.py`, `turn_taking.py`, `common_guideliines.py`): prompting guidance shipped inside the product and served to the AI builder.
- dg `api/services/workflow/greeting_validation.py`, `call_opening.py`: checks the opening line and handles it as its own step.
- ora `src/app/agentConfigs/voiceAgentMetaprompt.txt`: a metaprompt that writes voice-agent state-machine prompts.
- bo `bolna/models.py` `ConversationConfig`: silence re-prompts (`check_user_online_message` "Hey, are you still there", default after 10 s), hangup after 20 s of silence, `call_terminate=90` s, fillers and backchannels (off by default).

### B. Client endpoints and SDKs
- dg `ui/public/embed/`, `api/routes/public_embed.py`, `public_embed_chat.py`, `db/models.py` `EmbedTokenModel`: an embeddable web widget with scoped tokens. It also has a text-chat mode (`workflow_run_text_sessions`).
- dg `sdk/python`, `sdk/typescript`: generated from OpenAPI (`sdk/codegen`).
- pt `libraries/python`, `libraries/typescript`, with a parity test suite in `tests/parity`.
- um `frontend/`: a Next.js voice UI that speaks the OpenAI Realtime event protocol (`unmute/openai_realtime_api_events.py`).
- ora: a browser WebRTC client to OpenAI Realtime. `src/app/api/session/route.ts` mints the ephemeral key.

### C. Media transport and telephony
- dg `api/services/telephony/providers/`: twilio, plivo, exotel, telnyx, vonage, vobiz, cloudonix, whatsapp, and `ari` (Asterisk). `base.py` is the contract: `initiate_call`, `verify_webhook_signature`, `parse_status_callback`, `transfer_call`, `get_call_cost`, `provision_phone_number`.
- dg `routes/webrtc_signaling.py`: WebRTC signalling, ICE filtering of private and CGNAT candidates, TURN via coturn (`config/coturn`).
- dg voicemail: `api/services/pipecat/answer_classification.py` uses regex packs (English, Italian) with the order NO_MESSAGE > SCREENER > IVR > VOICEMAIL. `voicemail_handling.md` is the design note: leave a configured message on voicemail, say a screener line to call screeners.
- dg transfers: `api/services/telephony/call_transfer_manager.py` keeps transfer state in Redis with a claim step. `transfer_audio.py` plays hold audio and `workflow/transfer_introduction.py` handles the introduction.
- dg outbound: `services/campaign/` (orchestrator, dispatcher, retry, circuit breaker). Sources are CSV only (`sources/csv.py`). Call windows by weekday and time zone are in `campaign_orchestrator.py::_is_within_schedule`. An invalid time zone **fails open**, so the campaign keeps dialling.
- dg DNC: no list. "DNC" appears only as an outcome name in `db/workflow_client.py`.
- bo `bolna/input_handlers/telephony_providers/` and `output_handlers/telephony_providers/`: twilio, plivo, exotel, vobiz, freeswitch, sip_trunk. `input_handlers/dtmf.py` reads keypad input. `agent_manager/voicemail_handler.py` runs an LLM check on transcripts: a 30 s window, a check every 7 s, at least 7 words. Voicemail detection is off by default.
- bo `local_setup/telephony_server/twilio_api_server.py`: `/call` starts a Twilio call with `record=True`.
- ava `src/ari_client.py`, `src/rtp_server.py`, AudioSocket. `src/tools/telephony/`: attended, queue, live-agent, deferred and dialplan transfers, `voicemail.py`, `hangup_policy.py`, `vicidial.py`.
- ava `src/core/outbound_store.py` (SQLite) holds campaigns, leads and attempts. Defaults: a daily window of 09:00–17:00 local time, `max_concurrent=1`, 5 s between calls, voicemail drop on, `consent_enabled` off with `consent_timeout_seconds=5`, per-lead time zone and caller-ID override. Leads move through `pending|leased|dialing|amd_pending|in_progress|completed|failed|canceled`. Asterisk AMD results go in `amd_status` and `amd_cause`.
- pt `getpatter/carriers/` and `telephony/` (twilio, telnyx, plivo). `services/ivr.py` navigates IVRs with DTMF and detects loops (TF-IDF cosine) and silence. Answering-machine handling is in the carrier adapters.
- oap `examples/realtime/twilio`, `examples/realtime/twilio_sip`: Twilio Media Streams and SIP into a realtime session.
- um, uv: no telephony.

### D. Audio front end
- dg `api/native/rnnoise`: RNNoise noise suppression. `services/pipecat/audio_config.py` sets resampling. `call_audio_buffer.py` and `recording_router_processor.py` tap the recording.
- bo `local_setup/presets/ambient_noise` and `ambient_noise` (off by default): plays background office noise to the caller.
- ava `src/core/vad_manager.py`, `input_gain.py`, `audio_gating_manager.py`, `upstream_speech_evidence.py`.
- um: 24 kHz, 80 ms frames (`unmute/kyutai_constants.py`).

### E. Turn-taking and interruption
- dg `services/pipecat/run_pipeline.py`: start and stop turn strategies, a minimum word count to start a turn (`_resolve_turn_start_min_words`), separate turn configs for realtime models, a user-mute window during the opening (`_create_opening_input_gate`). It uses Smart Turn (see `evals/stt/providers/local_smart_turn_provider.py`).
- bo `ConversationConfig`: `number_of_words_for_interruption=1`, `interruption_backoff_period=100` ms, `incremental_delay=900` ms. Also `agent_manager/interruption_manager.py`.
- um `unmute/unmute_handler.py::determine_pause`: the STT model emits a pause prediction and the turn ends when it is above 0.6. `detect_long_silence`, `check_for_bot_goodbye`, `interrupt_bot`.
- pt `services/barge_in_strategies.py`. `services/redelivery.py`: after a barge-in it saves the (heard, unsaid) split and asks the LLM to finish the unsaid part on the next turn (opt-in).

### F. Speech recognition
- dg `evals/stt/` (`benchmark.py`, `audio_streamer.py`, providers deepgram, deepgram_flux, speechmatics, smart_turn) plus `evals/visualizer`: a streaming STT benchmark harness.
- bo `bolna/transcriber/`: about 14 providers, including Sarvam and Soniox. `transcriber_pool.py` keeps several warm STT connections and routes audio to the active one. `bolna/lid/` does language ID (Sarvam, Soniox). `LID_MODE` defaults to `shadow`, which logs detections but never switches language. `helpers/asr_keywords.py` handles key-term biasing.
- um: Kyutai streaming STT on `moshi-server`, fixed `STT_DELAY_SEC=0.5`.
- uv: no ASR. Audio is projected into the LLM (`ultravox/model/ultravox_model.py`).

### G. Understanding and dialogue state
- dg `api/services/workflow/dto.py`: a React Flow graph. Node types are `startCall`, `agentNode`, `endCall`, `globalNode`, `trigger`, `webhook`, `qa`. Edges carry `label`, `condition` (natural language) and optional `transition_speech` (text or recorded audio). `ExtractionVariableDTO` holds typed per-node variables (string, number, boolean). `workflow/audit.py` and `builder_validation.py` check graph rules from `NodeSpec.graph_constraints`. `pipecat_engine_variable_extractor.py` does the extraction.
- bo `bolna/models.py`: `GraphAgentConfig`, `GraphNode`, `GraphEdge` with typed `GraphEdgeParameter` (`allowed_values`), and deterministic `ExpressionCondition`/`ExpressionGroup` (AND/OR on context variables). `llms/decision_router.py` uses a small decision model to pick the edge, then fills edge parameters.
- ora `agentConfigs/customerServiceRetail/`: agent handoffs as a state machine.

### H. LLM and reasoning
- dg `services/pipecat/fallback_llm.py`: a bounded race between text LLM services. `realtime/` has adapters for OpenAI, Azure, Gemini Live, Grok, Nova Sonic and Ultravox realtime. Prompt caching is in `prompt_cache.py` and `gemini_prompt_cache.py`. `pipecat_engine_context_summarizer.py` compacts context. `spoken_tool_call_guard.py` stops the model from reading tool calls aloud.
- bo `llms/litellm.py` (any LiteLLM model), plus OpenAI, Azure, Bedrock and Gemini. `s2s/` covers OpenAI Realtime and Gemini Live.
- ora `chatSupervisor/supervisorAgent.ts`: a fast realtime "junior" model speaks while a stronger text model decides answers and tool calls.
- pt `services/fallback_provider.py`: tries LLM providers in order, marks failed ones unavailable and re-checks them in the background. `services/compaction.py` compacts context.
- um: any OpenAI-compatible server; vLLM by default. Tool calling is not supported (the README asks for a contribution).

### I. Tools, actions and integrations
- dg `db/models.py` `ToolModel`: JSONB definitions with `schema_version`, for HTTP API tools and MCP (`workflow/mcp_tool_session.py`). `ToolMutationReceiptModel` (`tool_mutation_receipts`) records side effects for idempotency.
- dg `WebhookDeliveryModel`: a durable outbox. It has a `delivery_uuid` idempotency key and a unique (run, node) pair. The payload is frozen at enqueue time. Secrets are re-resolved at send time from `credential_uuid`. Retries back off, and a 4xx or exhausted retries park the row in `dead_letter`. A sweeper re-queues overdue rows. Driven by `tasks/webhook_delivery.py`.
- dg `services/pipecat/pre_call_fetch.py`: fetches CRM context before the call (`PreCallFetchMode`: disabled, always, inbound, outbound).
- dg `services/telephony/external_pbx_writeback.py`: writes the outcome back to the PBX (for example ViciDial).
- bo `agent_types/webhook_agent.py`, and `task_manager.py::fire_pre_call_webhook`. The transfer tool fires only once (`has_transfer`, `task_manager.py` ~L3811).
- oap `realtime/session.py::_maybe_request_tool_approval`, `config.py` `RealtimeToolExecutionConfig.pre_approval_tool_input_guardrails`: a tool waits for human approval, and input guardrails run before and after approval.
- ava `src/tools/` (HTTP, MCP, A2A, business). `src/tools/execution_history.py` redacts tool parameters by default (`strict`).

### J. Knowledge and memory
- dg `KnowledgeBaseDocumentModel`, `KnowledgeBaseChunkModel`, `tasks/knowledge_base_processing.py`: Docling conversion and embeddings (`services/gen_ai/embedding`).
- bo `agent_types/knowledgebase_agent.py`, `models.py` `RagConfig` with LanceDB or MongoDB vector stores and a reranker.
- ora: citations required in supervisor output.

### K. Speech synthesis
- dg `services/pipecat/tts_cache/`, `routes/tts_cache.py`, `audio_file_cache.py`: caches TTS output. `WorkflowRecordingModel` stores pre-recorded prompt clips with their transcript and TTS metadata, for use as greetings and transition speech.
- bo `synthesizer/`: about 15 providers (Sarvam, Smallest, Pixa, ElevenLabs and others). `PronunciationRule` and `PronunciationDictionaryLocator` handle pronunciation. `helpers/tts_response_cache.py`, `tts_clips.py`.
- um `voices.yaml`, voice cloning server. ava `src/pipelines/` covers about 14 TTS/STT providers, including local ones.

### L. Orchestration runtime and session
- dg `WorkflowRunModel` pins `definition_id` and stores `model_configuration_snapshot`, so each call runs a frozen config. `services/pipecat/pipeline_worker.py`, `worker_runner.py`, `worker_sync/`.
- dg `call_concurrency/service.py`: per-org concurrent-call slots in Redis. Default `DEFAULT_ORG_CONCURRENCY_LIMIT=10`.
- bo `agent_manager/assistant_manager.py`, `task_manager.py` (10,430 lines; one class runs the whole call).
- um `unmute/quest_manager.py`: lifecycles for each STT and TTS connection.
- oap `realtime/session.py`, `voice/pipeline.py`.

### M. Latency engineering
- dg `services/pipecat/pipeline_metrics_aggregator.py`, `observability/pipeline_metrics.py`, `loop_lag.py`: event-loop lag, TTFB and TTFAT metrics.
- bo `task_manager.py::_stamp_llm_latency_dict`, `voicemail_handler.py::_record_latency`. `optimize_latency=True` by default.
- um `unmute/metrics.py`: Prometheus histograms for STT/TTS ping and "find instance" time. `unmute/loadtest/` holds a load-test client and a dummy TTS server.

### N. Safety, guardrails and abuse
- ora `agentConfigs/guardrails.ts`: classifies output as OFFENSIVE, OFF_BRAND, VIOLENCE or NONE and sends a corrective message.
- oap `RealtimeGuardrailsSettings.debounce_text_length` (default 100 characters): output guardrails run on every 100 characters of transcript.
- dg `services/workflow/embed_chat_limiter.py`: rate-limits the public embed. `campaign/circuit_breaker.py` pauses a campaign on provider 401/402/403 or a high failure rate (Redis sliding windows).
- No platform has a spam or fraud caller check for inbound calls.

### O. Security, identity, privacy and compliance
- dg auth: `services/auth/depends.py`. `AUTH_PROVIDER` is `local` by default; Stack Auth in SaaS mode. `UserModel.is_superuser` plus a superadmin UI (`ui/src/app/superadmin`, `impersonate`). Roles are org membership plus superuser only, with no per-role RBAC. `APIKeyModel` stores a hash and an 8-character prefix, with `last_used_at` and `archived_at`. `configuration/masking.py` masks provider keys in API responses. `routes/s3_signed_url.py` serves recordings by signed URL. Telephony webhook signatures are checked in `providers/*/` via `verify_inbound_signature`.
- dg privacy: `ENABLE_TELEMETRY=true` by default (PostHog, `services/posthog_client.py`). It strips database IDs (`call_concurrency/service.py::_without_ids`), but it is on unless you turn it off. No PII redaction of transcripts was found.
- um `unmute/recorder.py`: records client and server events as JSONL and leaves out user audio "for privacy reasons". Only on when `KYUTAI_RECORDINGS_DIR` is set.
- ava `admin_ui/backend/auth.py`: JWT plus a bcrypt user file. It writes a first-run password file. Outbound `consent_enabled` plays a consent prompt and waits for an answer.
- No platform has caller verification, OTP, voice anti-spoofing, data-residency controls or an audit log of operator actions. Dograh's campaign `logs` column only records state changes.

### P. Data platform
- dg `workflow_run_artifacts.py`: recording and transcript are uploaded from in-memory buffers before the completion job is queued. `WorkflowRunModel.recording_url`, `transcript_url`, `storage_backend` (s3 or minio). `services/filesystem/` has local, MinIO, S3 and null backends. `ENABLE_CALL_RECORDING_UPLOAD=true` by default. No retention job was found.
- dg `observability/call_events/events.py`: a stable diagnostic event schema ("add rather than rename"). `detail` is about 1 KB and never holds audio or transcript text, only its length.
- ava `src/core/call_history.py` (SQLite) with `CALL_HISTORY_RETENTION_DAYS`. The default is 0, which means records are kept forever.
- pt `dashboard/persistence.py`: in memory only, nothing written to disk.
- uv `ultravox/training/`, `data/`: training and fine-tuning loops for a speech LLM.

### Q. Evaluation and testing
- dg QA node (`dto.py` `QANodeData`, `services/workflow/qa/`, `tasks/run_integrations.py::_run_qa_nodes`): an LLM judge runs after the call, per node, with a fixed tag list (`node_specs/constants.py`): UNCLEAR_CONVERSATION, ASSISTANT_IN_LOOP, USER_FRUSTRATED, HEARING_ISSUES, DEAD_AIR, USER_DETECTS_AI and others. Defaults: `qa_min_call_duration=15` s, skip voicemail calls, `qa_sample_rate=100`%. QA tokens count toward usage.
- dg `workflow/prompt_replay.py` + `POST /{workflow_id}/prompt-replay`: replays turns from past calls through the draft's prompt composer and LLM, and returns tool calls as observations only. This is a regression check on real traffic.
- dg `campaign/traffic_split.py`: A/B split of a campaign across workflow versions (`variant_id = workflow:definition`), with stats per variant.
- dg `evals/stt/`: STT benchmark.
- pt `evals/` (`case.py`, `runner.py`, `llm_judge.py`, `assertions.py`): YAML/JSON suites of scripted user turns, a regex pre-filter, then an LLM-judge rubric. `test_mode.py` runs a call as text in the terminal.
- oap `realtime/testing.py`, `voice/testing.py`: scripted transports that fail on unexpected sends. Useful for contract tests without a network.
- ora `customerServiceRetail/simulatedHuman.ts`: a simulated-human agent.
- uv `evaluation/`: VoiceBench, BigBench, IFEval, AudioBench and conversation evals with a GPT judge.
- um `loadtest/`. None of the platforms has a TTS-voiced simulated caller dialling over the phone.

### R. Observability and analytics
- dg `deploy/observability/` (Prometheus, Grafana dashboards). Langfuse per org (`run_integrations.py`, `tracing_config.py`). OpenTelemetry spans on extraction. `services/reports/daily_report.py`, `run_report.py`. UI pages `overview`, `reports`, `usage`. `observability/active_calls.py`.
- dg cost: `WorkflowRunModel.usage_info` and `cost_info`, `pipecat/usage_metrics.py` (tokens per processor and model), and telephony cost from `provider.get_call_cost`.
- bo `helpers/analytics_helpers.py`: rolls up per-agent analytics (cost, extraction, conversation counts and spread).
- pt `pricing.py`: a default 2026 price table with per-model overrides. The dashboard bills by model. `observability/tracing.py`, `event_bus.py`.
- um `unmute/metrics.py` + `services/grafana`, `services/prometheus`.

### S. Operator studio and release management
- dg `WorkflowDefinitionModel` holds versions (`status` draft, published or archived; `version_number`; `published_at`; release notes in `extra_metadata`). `WorkflowModel.released_definition_id` points at the live version. Routes in `routes/workflow.py`: `create-draft`, `publish` (the full validation gate runs here, while drafts may be incomplete), `versions`, `version-summaries`, `versions/{id}/metadata`, `duplicate`, `prompt-preview`, `prompt-replay`. No explicit rollback route was found; the only path seen is copying an old version into a new draft. No environments (dev, staging, prod) and no approval step.
- dg AI builder: `db/models.py` `BuilderRunModel` with LangGraph checkpoint tables, and `services/workflow/authoring`, `builder_runtime`.
- dg templates: `WorkflowTemplates`, `routes/workflow.py` `/templates`.
- ava `admin_ui/backend/api/config.py`: edits YAML config with backups (`MAX_BACKUPS=5`) and rolls back if a write fails. `agents_store.py`, `export_agents_yaml.py`.
- bo: agent CRUD in Redis (`local_setup/quickstart_server.py`), with no versions.

### T. Human in the loop and handoff
- dg `workflow/agent_transfer.py`, `agent_handoff_context.py`, `telephony/call_transfer_manager.py`, `routes/telephony.py::complete_transfer_function_call`.
- ava `src/tools/telephony/attended_transfer.py`, `queue_transfer.py`, `live_agent_transfer.py`, `cancel_transfer.py`, `check_extension_status.py`; `src/core/transfer_handoff.py`, `handoff_journal.py`.
- oap tool approval (see I) is the only real HITL gate before an action. No platform has agent assist, whisper or a live takeover console.

### U. Platform infrastructure
- dg `docker-compose.yaml`: postgres, redis, minio, nginx, coturn, api, ui, cloudflared. `deploy/helm/dograh/templates/`: web, UI and ARQ-worker deployments with HPA, a KEDA ScaledObject for web, PDBs, a migrate job, Gateway API HTTPRoutes and an optional in-cluster Postgres, Redis and MinIO. `remote_up.sh`, `deploy/hostinger`.
- dg multi-tenancy: `OrganizationModel` with users many-to-many, every query scoped by `organization_id`. Billing and quota moved to an external "MPS" service (`services/mps_billing.py`, `quota_service.py`); the in-database quota columns are marked deprecated. `OrganizationUsageCycleModel` stores usage per period. `price_per_second_usd` is set per org.
- bo `local_setup/docker-compose.yml`: bolna-app, redis, ngrok, twilio-app, plivo-app. No database, no tenants, no auth.
- um `docker-compose.yml` (traefik, frontend, backend, tts, stt, vLLM), `swarm-deploy.yml`. GPU use: LLM 6.1 GB, STT 2.5 GB, TTS 5.3 GB of VRAM.
- ava: several compose files (GPU, host, local core).

### V. Reliability and operations
- dg: LLM race fallback, campaign circuit breaker, a durable completion lease with per-step checkpoints (`tasks/workflow_completion.py` runs extraction, then disposition, integrations, billing and PBX; the sweeper retries only unfinished steps), and the webhook dead-letter queue. `telephony/outbound_readiness.py` and `failure_reporting.py`. `errors/failure.py` classifies failures.
- bo: STT keep-alive and liveness tests, and the warm transcriber pool. Each transcriber falls back to the last interim result when no final arrives.
- um `service_discovery.py::find_instance`: tries up to three STT/TTS instances with a 0.5 s timeout each. A full instance rejects fast (`MissingServiceAtCapacity`). Misses are counted in Prometheus.
- ava `src/providers/connection_recovery.py`, `no_input_watchdog.py`, `call_diagnostics.py`, `preflight.sh`.
- pt `fallback_provider.py`.

### W. Developer experience and governance
- dg `AGENTS.md`/`CLAUDE.md` in the repo and in submodules, the MCP server (`api/mcp_server`), `docs/` (Mintlify), and release-please.
- ava `GOVERNANCE.md`, `SECURITY.md`, `install.sh`, `cli/`.
- pt `scripts/check_feature_docs_drift.py`: a CI check that docs match features. `create-getpatter` scaffolder.
- Licences: all the platforms above are permissive (MIT or BSD-2). Watch model weights, not code. Ultravox inherits the Llama 3.x or Gemma licence of its backbone. Kyutai and Moshi weights have their own model-card licences, which were not checked here. Dograh is a fork of Pipecat (BSD-2), so it is clean. Bolna's MIT code calls hosted providers whose terms apply on their own.

## 3. How a call moves end to end

### Dograh (most complete)
1. **Start.** Outbound: `POST /telephony/initiate-call` (`routes/telephony.py::initiate_call`) or a campaign. A campaign imports a CSV into `queued_runs`, then `campaign_orchestrator.py` checks the schedule window, the per-org concurrency slot (`call_concurrency`) and quota (`quota_service.py`), then `campaign_call_dispatcher.py` calls `provider.initiate_call`. Inbound: a carrier webhook hits `handle_inbound_telephony`. It detects the provider, verifies the signature, maps the number to a workflow (`inbound_routing.py`) and creates a `WorkflowRunModel` (`_create_inbound_workflow_run`). Browser: WebRTC signalling (`routes/webrtc_signaling.py`) or the embed widget.
2. **Media.** The carrier opens a WebSocket (`websocket_endpoint`, or `websocket_ari_endpoint` for Asterisk). `run_pipeline.py::run_pipeline_telephony` builds the transport (`transport_setup.py`), audio config, RNNoise, the STT/LLM/TTS chain from `service_factory.py`, or a realtime model.
3. **Config freeze.** The run stores `definition_id` and `model_configuration_snapshot`, so a mid-call publish does not change the live call.
4. **Opening.** Optional pre-call CRM fetch (`pre_call_fetch.py`), then the greeting or a recorded clip. While the greeting plays, `answer_supervisor.py` and `answer_classification.py` decide between a person, voicemail, a screener and an IVR. On voicemail it raises `VoicemailDetectedException` and drops the configured message.
5. **Dialogue.** `workflow/pipecat_engine.py` walks the graph. Each `agentNode` has a prompt, tools and extraction variables. Edges fire on LLM-judged conditions with optional transition speech. `globalNode` holds shared instructions. Tools: HTTP, MCP, transfer (`call_transfer_manager`) and end call.
6. **Teardown.** `event_handlers.py` records `call_status` (how the call ended) and a cautious fallback disposition, flushes the transcript coordinator, stops the recording and uploads audio and transcript to S3 or MinIO (`workflow_run_artifacts.py`). It records the outcome for the circuit breaker, then queues `process_workflow_completion`.
7. **Post-call (ARQ).** Under a lease with per-step checkpoints: `final_extraction.py` (call variables plus one dedicated disposition request), disposition mapping, `run_integrations` (QA nodes with sampling, Langfuse, webhook nodes into the durable outbox), billing to MPS, and PBX write-back.
8. **Dashboards.** UI `workflow/[id]/runs`, `recordings`, `reports`, `usage`, `overview`, plus Grafana and Langfuse. Recordings are served by signed URL.

### AVA (most complete for telephony)
1. **Start.** Inbound: Asterisk dialplan into ARI/Stasis (`src/ari_client.py`), with media over AudioSocket or RTP (`src/rtp_server.py`). Outbound: the admin UI creates a campaign and imports leads (`admin_ui/backend/api/outbound.py`). `outbound_store.py` leases leads inside the local daily window, up to `max_concurrent`, with `min_interval` seconds between calls.
2. **Answer.** Asterisk AMD sets `amd_status`. A machine gets a voicemail drop (uploaded clip or TTS). A person optionally hears the consent prompt (5 s timeout) and then goes to the agent.
3. **Pipeline.** `src/engine.py` + `src/core/transport_orchestrator.py`. Either a full-duplex provider (`src/providers/openai_realtime.py`, `google_live.py`, `elevenlabs_agent.py`, `deepgram.py`, `local.py`) or a modular pipeline (`src/pipelines/orchestrator.py`). VAD, gain and gating are in `src/core/`. `no_input_watchdog.py` re-prompts on silence.
4. **Actions.** `src/tools/`: transfers (attended, queue, live agent), hangup policy, voicemail, HTTP, MCP and A2A tools, ViciDial disposition. Tool parameters are redacted in history by default.
5. **Post-call.** `src/post_call_summary.py` writes a summary with the configured provider and never silently swaps to another (to avoid sending a transcript to an unintended endpoint). `src/core/call_history.py` writes to SQLite. Retention defaults to forever.
6. **Dashboards.** Admin UI `calls`, `live_status`, `logs`, `log_events`. `src/live_status_publisher.py` pushes live status.

## 4. What a production team gets for free vs must still build

**Free, if you adopt Dograh (BSD-2):**
- Graph builder with typed nodes and edges, a draft/publish gate and a config frozen for each run.
- Nine carrier adapters behind one contract (including Exotel and Vobiz for India), WebRTC with TURN, and an embed widget.
- Voicemail, screener and IVR classification at answer time. Transfers.
- Campaigns with schedule windows, retries on busy, no-answer or voicemail (default two retries, 120 s apart), and a circuit breaker.
- Post-call extraction, dispositions, sampled LLM-judge QA, a durable webhook outbox with idempotency keys and dead-letter, and Langfuse traces.
- Org tenancy, hashed API keys, a per-org concurrency cap, usage and cost per run, Helm charts with HPA and KEDA.
- Prompt replay over past calls and an A/B traffic split across versions.

**Free from the others:**
- Bolna: Indian STT/TTS/LID adapters and a warm transcriber pool.
- Unmute: semantic pause detection and capacity-aware service discovery.
- Patter: an eval-suite format, an LLM-judge runner and a pricing table.
- OpenAI Agents SDK: tool-approval and guardrail primitives, plus scripted test transports.
- AVA: an Asterisk-native dialer with AMD and a consent prompt.

**Must still build (none of them has it):**
- A DNC/suppression list and a check of it before each dial. Also regulator rules: calling-hour law, caller-ID rules, consent records per jurisdiction.
- Caller verification (OTP, step-up), voice anti-spoofing, and spam or fraud screening on inbound calls.
- PII redaction of transcripts and recordings, and retention or deletion jobs (Dograh keeps everything; AVA keeps forever by default). Legal hold, subject access and erasure. Data-residency pinning.
- RBAC beyond org member and superuser. An audit log of operator actions (who published, who listened to a recording).
- Environments (dev, staging, prod) for agent configs, approval before publish, one-click rollback and config diffs.
- A deterministic gate before side-effecting actions. Dograh's tools fire on LLM decision; only the OpenAI SDK has an approval hook.
- Simulated callers voiced by TTS over real telephony, golden audio sets per language, and calibration of the LLM judge against human labels.
- Per-turn latency SLOs and alerts tied to a client-side clock. STT/TTS provider failover (Dograh and Patter fail over LLMs only).
- Status page, incident runbooks, chaos tests.
- Tamil and code-switched evaluation. Bolna's LID ships in shadow mode, and Dograh's voicemail patterns are English and Italian only.

## 5. Concepts this suggests our blueprint is missing (generic)

1. **Answer-time classification** (person, voicemail, screener, IVR) as its own step, separate from end of turn, with a precedence order. Fits C or E.
2. **Two outcome fields:** a *call status* (how the call ended, always known) and a *disposition* (what it achieved, inferred). Record a cautious fallback before teardown, so a killed pipeline still leaves an outcome. Fits I/P.
3. **Durable post-call completion:** a lease plus per-step checkpoints (extraction, integrations, billing, write-back), with a sweeper that retries only unfinished steps. Fits L/V.
4. **Webhook outbox:** payload frozen at enqueue, secrets resolved at send time, a delivery idempotency key, a dead-letter state. Fits I.
5. **Tool mutation receipts:** a stored record of each side effect, keyed so retries never repeat it. Fits I.
6. **Config snapshot per run:** pin the version ID and the resolved model config on the call record. Fits L/S.
7. **Prompt replay on real traffic:** re-run past turns through a draft's prompts before publishing. This is a regression gate that needs no simulator. Fits Q/S.
8. **Version traffic split:** route a share of calls to a candidate version and compare outcomes per variant. Fits Q/S.
9. **Sampled post-call QA with a fixed tag taxonomy** (loop, dead air, hearing issues, user detects AI, frustration), a minimum call length and a sample rate. Count QA cost as usage. Fits Q/R.
10. **Stable diagnostic event schema:** small payloads, no transcript text, keys only added and never renamed. Fits P/R.
11. **Campaign circuit breaker:** pause on provider auth or billing errors (401/402/403) or on a pipeline failure rate over a sliding window. Fits V.
12. **Per-tenant concurrency slots and capacity-aware discovery:** an instance at capacity rejects fast and the client tries the next one. Fits U/V.
13. **Fail-closed rules:** Dograh's schedule fails *open* on a bad time zone. The blueprint should say which checks fail closed: consent, calling hours, suppression. Fits N/O.
14. **No silent provider swap for transcripts:** never send a transcript to a fallback vendor the operator did not configure (AVA `post_call_summary.py`). Fits O/V.
15. **Barge-in re-delivery:** save the heard and unsaid split, and resume the unsaid part if it still matters. Fits E.
16. **Shadow mode for risky runtime switches:** log what language ID would do before letting it act (Bolna `LID_MODE=shadow`). Fits F/Q.
17. **Telemetry default:** vendor product analytics should be off by default and documented as a data flow. Fits O/W.
18. **Recorded prompt assets:** human-recorded clips with their transcript, used for greetings and transitions, versioned with the agent. Fits K/S.
