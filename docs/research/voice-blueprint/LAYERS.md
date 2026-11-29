# Full-stack voice agent blueprint: layers (draft seed, 29 Nov 2026)

These layers are generic and provider-neutral. Anything specific to one product (civic routing, Tamil, one vendor) lives in **Z. Domain pack**, not in the core map.

| ID | Layer | Covers |
|---|---|---|
| A | Product and conversation design | Persona, scope, success metric, flows, repair strategies, confirmation styles, error prompts, ending a call, accessibility of the conversation |
| B | Client endpoints and SDKs | Web, mobile, embed widget, phone; mic permissions, device selection, reconnect, background tabs, push-to-talk, captions |
| C | Media transport and telephony | WebRTC/SFU, WebSocket audio, SIP/PSTN, codecs, jitter buffer, packet loss, TURN, DTMF, transfer, voicemail detection, outbound dialling, caller ID and carrier rules |
| D | Audio front end | Resampling, AEC/NS/AGC, VAD, noise and music handling, audio provenance, recording taps |
| E | Turn-taking and interruption | Endpointing, semantic end of turn, barge-in, false interruptions, backchannels both ways, stop cues, holding the floor, silence and re-prompts |
| F | Speech recognition | Streaming partials and finals, language ID, code-switching, key terms and biasing, diarization, confidence, hallucination on silence, number and entity formats, WER per segment |
| G | Understanding and dialogue state | Intent, slots, entity resolution, corrections, multi-intent, digressions, state machine or graph, memory of the call |
| H | LLM and reasoning | Model choice and routing, prompts as versioned assets, structured output, streaming, context window management, caching, fallback models, determinism where needed |
| I | Tools, actions and integrations | Tool schemas, blocking vs async tools, idempotency, timeouts, retries, side-effect safety, webhooks, MCP, CRM/ticketing |
| J | Knowledge and memory | RAG, knowledge base freshness, citations, per-user memory across calls, retention of memory |
| K | Speech synthesis | Voice choice, streaming first chunk, text normalization, pronunciation lexicon, SSML/prosody, speed, cancellation, caching, multiple languages |
| L | Orchestration runtime and session | Pipeline/frame model, cancellation, session state, resume after disconnect, concurrency per worker, graceful shutdown, versioned agent config per session |
| M | Latency engineering | Budget per stage, measurement (client clock), speculative work, warm pools, region placement, p50/p95/p99 targets |
| N | Safety, guardrails and abuse | Prompt injection via speech, harmful content, emergency escalation, refusal, output checks before speech, spam and fraud calls, rate limits |
| O | Security, identity, privacy and compliance | AuthN/Z, caller verification, PII redaction, encryption, secrets, consent and disclosure of recording/AI, retention and deletion, data residency, audit log, voice spoofing |
| P | Data platform | Recordings, transcripts, events schema, storage tiers, retention jobs, labelling, dataset curation, training/fine-tune loops |
| Q | Evaluation and testing | Unit and contract tests, audio replay, simulated callers (LLM personas, TTS-voiced), golden sets, regression gates, load and soak, human listening review, LLM-as-judge with calibration, A/B and canary |
| R | Observability and analytics | Traces per turn, logs, metrics, dashboards, alerts, SLOs, per-call review, funnel and outcome analytics, cost per call |
| S | Operator studio and release management | Agent builder, prompt and flow editing, versions, environments, approvals, rollback, test panel, config diffs |
| T | Human in the loop and handoff | Warm/cold transfer, agent assist, whisper, takeover, queueing, callback, review queues |
| U | Platform infrastructure | Deploy, autoscaling, GPU/CPU capacity, multi-tenancy, quotas, billing and metering, CI/CD, IaC, environments |
| V | Reliability and operations | Provider failover, circuit breakers, graceful degradation, chaos tests, incident runbooks, status page, capacity planning |
| W | Developer experience and governance | Docs, SDKs/APIs, local dev, reproducible builds, licences of dependencies, model and data cards, red-teaming, bias checks |
| Z | Domain pack (per product) | For NammaKural: civic routing, channels, mandates, Tamil register, case lifecycle, status loop |
