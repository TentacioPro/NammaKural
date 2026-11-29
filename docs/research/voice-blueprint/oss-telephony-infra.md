# OSS telephony, realtime media and platform infrastructure (29 Nov 2026)

Scope: blueprint layers B (client endpoints), C (media transport and telephony), D (audio front end), L (orchestration runtime), U (platform infrastructure), V (reliability) and O (compliance). This file is generic. Product choices go in the Z domain pack.

Method: stars, licence and last push come from `gh api repos/OWNER/REPO` on 29 Nov 2026. Code facts come from shallow clones in `D:\NammaKural\scratch\oss\` (paths below are relative to each clone). Nothing was installed or run.

## 1. Summary table

Copyleft flags: **GPL**, **AGPL**, **MPL** are marked in bold. "NOASSERTION" on GitHub was resolved by reading the LICENSE file.

| Repo | Stars | Licence | Last push | Role |
|---|---|---|---|---|
| livekit/livekit | 22,436 | Apache-2.0 | 2026-11-28 | WebRTC SFU (Go), rooms, TURN built in |
| livekit/agents | 15,400 | Apache-2.0 | 2026-11-29 | Python agent worker framework, dispatch, AMD, SIP helpers |
| livekit/agents-js | 978 | Apache-2.0 | 2026-11-28 | Node agent worker framework |
| livekit/client-sdk-js | 669 | Apache-2.0 | 2026-11-24 | Browser client SDK |
| livekit/sip | 504 | Apache-2.0 | 2026-11-29 | SIP-to-room bridge (Go), RTP, DTMF, REFER |
| livekit/egress | 378 | Apache-2.0 | 2026-11-29 | Recording/export (below 500 stars; listed as the LiveKit recording path) |
| livekit/livekit-helm | 129 | Apache-2.0 | 2026-11-04 | Helm charts for server, egress, ingress (below 500) |
| pion/webrtc | 16,935 | MIT | 2026-11-27 | Pure Go WebRTC stack (LiveKit builds on Pion) |
| versatica/mediasoup | 7,428 | ISC | 2026-11-27 | SFU library (C++ worker, Node/Rust API) |
| meetecho/janus-gateway | 9,215 | **GPL-3.0** | 2026-11-27 | General WebRTC gateway with SIP plugin |
| coturn/coturn | 14,605 | BSD-3-Clause (file header) | 2026-11-27 | STUN/TURN server |
| pipecat-ai/pipecat | 17,504 | BSD-2-Clause | 2026-11-29 | Python voice pipeline, many transports and telephony serializers |
| pipecat-ai/pipecat-client-web | 327 | BSD-2-Clause | 2026-11-28 | Browser client (RTVI protocol); below 500 |
| daily-co/daily-js | 146 | BSD-2-Clause | 2026-11-07 | Daily browser SDK (open SDK, closed service); below 500 |
| signalwire/freeswitch | 5,337 | **MPL-1.1** | 2026-11-26 | Softswitch / media server |
| asterisk/asterisk | 3,728 | **GPL-2.0** (dual licence via Sangoma) | 2026-11-20 | PBX, ARI, AudioSocket, WebSocket media channel |
| kamailio/kamailio | 3,010 | **GPL-2.0+** | 2026-11-28 | SIP proxy / registrar / load balancer |
| sipcapture/homer | 2,037 | **AGPL-3.0** | 2026-11-20 | SIP capture and troubleshooting |
| drachtio/drachtio-server | 340 | MIT | 2026-11-27 | SIP server driven from Node; jambonz core; below 500 |
| jambonz/jambonz-feature-server | 104 | MIT | 2026-11-19 | jambonz call logic ("verbs"); no single main repo exists; below 500 |
| amigniter/mod_audio_stream | 241 | **AGPL-3.0** | 2026-10-21 | FreeSWITCH module: stream call audio to a WebSocket; below 500 |
| CyCoreSystems/audiosocket | 118 | Apache-2.0 | 2025-10-17 | Go library for Asterisk AudioSocket; stale, below 500 |
| sippy/rtpproxy | 483 | BSD-2-Clause | 2026-11-27 | RTP relay for SIP proxies; just below 500 |
| exotel/Agent-Stream | 15 | MIT | 2026-11-16 | Exotel AgentStream bridges (India CPaaS) |
| plivo/plivo-stream-sdk-python | 1 | n/a | 2026-11-23 | Plivo audio stream SDK (India-relevant CPaaS) |

Notes:
- jambonz has no "main" repo with stars. The org is split into `jambonz-feature-server`, `jambonz-api-server`, `sbc-inbound`, `sbc-outbound`, `jambonz-webapp`. All are MIT and under 200 stars. The project is active.
- FreeSWITCH `mod_audio_fork` used to live in `drachtio/drachtio-freeswitch-modules`. That repo now returns 404. `jambonz/freeswitch-modules` also returns 404. Status of the module's public source: **to verify**. The AGPL `mod_audio_stream` is the visible open alternative.
- Repos under 500 stars are kept only where they are the official piece of a larger stack.

## 2. Findings per layer

### B. Client endpoints and SDKs

**LiveKit client-sdk-js** (`livekit_client-sdk-js`)
- Default capture flags: `echoCancellation`, `noiseSuppression`, `autoGainControl` and `voiceIsolation` are all `true` (`src/room/defaults.ts:19-22`). `voiceIsolation` overrides `noiseSuppression` where the browser supports it (`src/room/track/options.ts:299-303`).
- Reconnect: `DefaultReconnectPolicy` retries 10 times. Delays are 0, 300, 1200, 2700, 4800 ms, then 7000 ms five times (`src/room/DefaultReconnectPolicy.ts`). The first retry adds up to 500 ms jitter so clients that dropped together spread out.
- Two reconnect kinds: a "resume" keeps the session and ICE; a "full reconnect" rejoins (`fullReconnectOnNext` in `src/room/RTCEngine.ts`). The server can disable resume by config.
- Background tabs: the room listens to `visibilitychange` and the `freeze` event (`src/room/CoreRoom.ts:1046,1285`). On return to visible it calls `startAudio()` to resume playback (`CoreRoom.ts:1275`). `disconnectOnPageLeave` hooks `pagehide` and `beforeunload`.
- Autoplay: `startAudio()` must run from a user gesture; the room emits a playback status change when audio is blocked. There is an iOS dummy audio element workaround (`CoreRoom.ts:222`).
- Device switching: a `devicechange` listener and `switchActiveDevice(kind, deviceId, exact)` (`CoreRoom.ts:367,1434`). Output device uses `setSinkId` where supported.
- Agent awareness: `LocalParticipant` tracks the first active agent participant (`src/room/participant/LocalParticipant.ts:157`).

**Pipecat client-web** (`pipecat-ai_pipecat-client-web/client-js`)
- Transport is an abstract class (`client/transport.ts:28`). Concrete transports (Daily, small WebRTC, WebSocket) live in `pipecat-client-web-transports` (31 stars).
- Device API is uniform: `getAllMics`, `updateMic`, `updateSpeaker`, `enableMic` (`transport.ts:147-160`).
- Events use the RTVI protocol: `botStartedSpeaking`, `botInterrupted`, `userStartedSpeaking`, `vadUserStartedSpeaking`, `botOutput` (`rtvi/events.ts`). These let the UI show captions and stop the bot's audio on interruption.
- Reconnect is a transport concern. The client only re-inits media state on reconnect (`client.ts:813` comment). No shared retry policy was found in the client core.

**Daily (daily-js)**: open SDK, closed service. Pipecat's own SIP transport copies the Daily dial-in/dial-out event names on purpose so bots can swap transports (`pipecat/src/pipecat/transports/sip/transport.py` docstring).

Gaps a client layer must still own: mic permission UX, a "tap to start audio" control, wake lock on mobile, and what happens when the OS suspends a backgrounded tab (WebRTC audio usually keeps running; timers and VAD in JS may not).

### C. Media transport and telephony

**SFU options**
- LiveKit server: SFU plus built-in TURN. Helm sample opens TURN UDP 3478 (`livekit_livekit-helm/server-sample.yaml:40`).
- mediasoup: a library, not a server. You write the signalling. ISC licence.
- Janus: general gateway with a SIP plugin. GPL-3.0 means care if you ship modified code to others.
- pion/webrtc: build-your-own in Go. MIT.
- coturn: standalone TURN for any of the above. Needed when UDP is blocked (corporate networks, some mobile carriers); run TURN over TCP/TLS 443 as a fallback.

**LiveKit SIP bridge** (`livekit_sip`)
- Defaults: SIP 5060, SIP TLS 5061, RTP ports 10000-20000 (`pkg/config/config.go:41-46`).
- Media timeouts: 30 s for the first packet, then 15 s of no RTP ends the call (`pkg/sip/media_port.go:46-47`). RTP draining idle timeout 30 s (`config.go:52`).
- Capacity: `max_cpu_utilization` defaults to 0.9 (`config.go:222`); `max_active_calls` enables affinity routing (`config.go:112`).
- Codecs: G.711, G.722, AMR-WB via `livekit/media-sdk` (`pkg/sip/media_codecs.go`). Opus is not on the PSTN side.
- Jitter buffer is off by default and can be enabled, or enabled for a share of calls (`enable_jitter_buffer`, `enable_jitter_buffer_prob`, `config.go:149-150`). This is a canary knob.
- DTMF: RFC 4733 `telephone-event` is parsed from SDP; in-band audio DTMF is an option (`audio_dtmf`, `config.go:148`). Inbound PIN entry by DTMF exists (`pkg/sip/inbound.go:1436`).
- Transfer: real SIP REFER with NOTIFY tracking of the outcome (`pkg/sip/protocol.go:310-582`).

**LiveKit agents telephony helpers** (`livekit_agents/livekit-agents/livekit/agents`)
- Cold transfer: `transfer_sip_participant(participant, transfer_to, play_dialtone=True)` (`job.py:858`). The trunk provider must allow transfer.
- Warm transfer: `beta/workflows/warm_transfer.py` dials a human, gives them a summary, then merges calls. It has `connect_to_caller`, `decline_transfer` and `voicemail_detected` tools. A Twilio Connector variant exists.
- DTMF: `beta/tools/send_dtmf.py` and `beta/workflows/dtmf_inputs.py`.
- Answering machine detection: `voice/amd/detector.py`. Defaults: `idle_timeout` 10 s, `voicemail_idle_timeout` 10 s, hard `timeout` 60 s, `inference_timeout` 2 s, `max_uncertain_turns` 3. It waits 1.5 s of silence before speaking to a machine. It is STT + classifier based, not tone-only.

**Asterisk** (sparse clone `asterisk`)
- AudioSocket: a simple TCP framing. Message kinds: hangup `0x00`, UUID `0x01`, DTMF `0x03`, audio slin 8 kHz `0x10`, and slin 12/16/24/32/44/48/96/192 kHz `0x11`-`0x18`, error `0xFF` (`include/asterisk/res_audiosocket.h`).
- ARI `externalMedia` (`rest-api/api-docs/channels.json:2006`): `encapsulation` is `rtp` (default), `audiosocket` or `none`; `transport` is `udp` (default), `tcp` or `websocket`; `connection_type` is `client` (default) or `server` (websocket only).
- New `chan_websocket.c` (2025, GPL-2.0): WebSocket media channel with control commands `ANSWER`, `HANGUP`, `FLUSH_MEDIA`, `MARK_MEDIA`, `PAUSE_MEDIA`, `MEDIA_XOFF`/`MEDIA_XON` flow control, `START_MEDIA_BUFFERING`, `DTMF_END`. `FLUSH_MEDIA` is the barge-in primitive.
- Classic AMD app (`configs/samples/amd.conf.sample`): `total_analysis_time` 5000 ms, `initial_silence` 2500 ms, `greeting` 1500 ms, `after_greeting_silence` 800 ms, `maximum_number_of_words` 2. Energy-based and English-greeting tuned. Expect poor accuracy on Indian voicemail prompts; treat as a first filter only.

**FreeSWITCH**
- Pattern: a media bug forks call audio to a WebSocket (`mod_audio_fork`, `mod_audio_stream`). Bidirectional audio lets the bot play back on the same socket.
- `mod_audio_stream` is AGPL-3.0. Using it inside a network service may trigger source-offer duties. Flag for legal review.
- jambonz drives FreeSWITCH through drachtio. Its `listen` verb uses the media bug named `audio_fork` (`jambonz_jambonz-feature-server/lib/tasks/listen.js:62`).

**jambonz** (`jambonz_jambonz-feature-server/lib/tasks`)
- Verbs relevant to AI: `listen` (WebSocket audio), `llm` with speech-to-speech adapters `openai_s2s`, `google_s2s`, `elevenlabs_s2s`, `ultravox_s2s`, `voice_agent_s2s` (`lib/tasks/llm/llms/`), `dtmf`, `sip_refer`, `dial`, `enqueue`/`dequeue`, `transcribe`.
- `listen` defaults: `mixType` `mono`, `sampleRate` 8000, bidirectional audio on unless disabled (`listen.js:45-56`). Options include `passDtmf`, `playBeep`, `maxLength`.
- AMD (`lib/utils/amd-utils.js:64-84`): STT word-count based. `thresholdWordCount` 9, `noSpeechTimeoutMs` 5000, `decisionTimeoutMs` 15000, `toneTimeoutMs` 20000, `greetingCompletionTimeoutMs` 2000.

**CPaaS media stream WebSocket pattern** (from Pipecat serializers, `pipecat-ai_pipecat/src/pipecat/serializers/`)

| Provider | Audio in | Barge-in message | DTMF | File |
|---|---|---|---|---|
| Twilio Media Streams | base64 μ-law 8 kHz in JSON `media` | `{"event":"clear"}` | `dtmf` event | `twilio.py` |
| Plivo | base64 μ-law 8 kHz; send with `playAudio` | `clearAudio` | `dtmf` event | `plivo.py` |
| Exotel AgentStream | base64 16-bit linear PCM, 8/16/24 kHz via `?sample-rate=` | `clear` | `dtmf` event | `exotel.py`, `exotel_Agent-Stream/docs/AGENTSTREAM_WSS_PROTOCOL.md` |
| jambonz | binary L16 frames (not base64) | per serializer | `dtmf` event | `jambonz.py` |
| Telnyx, Vonage, Genesys | serializers present | | | same folder |

- Twilio serializer hangs up the call via REST on pipeline end when `auto_hang_up=True` (default). Exotel and Plivo have similar hang-up hooks.
- `mark` events confirm what audio was actually played. Use them to cut the transcript of the bot's turn at the true interruption point.

### D. Audio front end

- Browser path: rely on WebRTC AEC/NS/AGC (LiveKit defaults all on). Do not stack a second server-side NS on browser audio without testing; it can clip speech.
- Phone path: 8 kHz narrowband (G.711) is the normal case. Exotel can deliver 16 kHz linear PCM, which helps ASR. G.722/AMR-WB need a trunk that supports wideband.
- Resampling sits in the transport/serializer (`_resample_audio_in` in Pipecat serializers). Every hop must state its sample rate.
- Recording taps: LiveKit Egress (room or track), FreeSWITCH/Asterisk native recording, or CPaaS-side recording. Pick one place as the source of truth to avoid double consent prompts and double storage.
- Silence fillers and dial tones are explicit components in `livekit_sip` (`pkg/sip/silence_filler.go`, `dialtone.go`). Comfort noise and hold audio need a design, not a default.

### L. Orchestration runtime and session

**LiveKit agents worker** (`livekit-agents/livekit/agents/worker.py`)
- Worker connects to the LiveKit server by WebSocket and registers. The server sends `AvailabilityRequest` for each job. The worker answers `available: true/false` (`_answer_availability`, line 1431). Assignment timeout is 7.5 s (line 60).
- Load: default `load_fnc` is CPU percent, a moving average of 5 samples at 0.5 s (about 2.5 s window) (lines 90-118). It reads cgroup v2 limits in containers (`utils/hw/cpu.py`).
- `load_threshold` defaults to 0.7 in production and infinity in dev (line 155). Above it the worker reports `WS_FULL` and gets no new jobs (line 1593). Status is pushed every 1.5 s; load is checked every 0.5 s (lines 61-62).
- Warm pool: `num_idle_processes` defaults to `min(cpu_count, 4)` in production, 0 in dev (line 214). The pool shrinks as load rises: target idle = `ceil((threshold - load) / load_per_job)` (lines 865-876). This is the cold-start defence.
- Isolation: one process per job on Linux/macOS, threads on Windows (line 133).
- Memory: warn at 1000 MB per job; kill limit off by default (`job_memory_limit_mb=0`).
- Draining: on SIGTERM/SIGINT the worker stops taking jobs and waits for running jobs, up to `drain_timeout` 3600 s (line 71). Helm sample for the LiveKit server sets `terminationGracePeriodSeconds: 18000` (5 h) (`livekit_livekit-helm/livekit-server/values.yaml:13`). Your agent pods need a grace period at least as long as the longest call you allow.
- Timeouts: process init 10 s, shutdown 10 s, `session_end_timeout` 300 s.
- Dispatch: setting `agent_name` turns on explicit dispatch. Jobs then come from the user token or the `AgentDispatch` API, not automatically per room.
- No agent Helm chart or k8s manifest ships in `livekit/agents`. Autoscale on the worker's own load metric (Prometheus) or on CPU, and scale down only through drain.

**Pipecat**
- One pipeline per session. `PipelineWorker` cancels an idle session after `IDLE_TIMEOUT_SECS = 300` (`src/pipecat/pipeline/worker.py:105`).
- The dev runner (`src/pipecat/runner/run.py`) is a FastAPI server with a `/start` endpoint for WebRTC, Daily, LiveKit and telephony WebSockets. It is for development, not a scheduler.
- Production deploy in the repo is Pipecat Cloud (closed). Templates: `src/pipecat/cli/templates/server/Dockerfile.jinja2` and `pcc-deploy.toml.jinja2` (`agent_profile = "agent-1x"/"agent-2x"`, `[scaling] min_agents = 1`).
- Self-hosting Pipecat means you build the dispatcher, warm pool, drain and per-node concurrency yourself. `examples/multi-worker/` shows a message bus (Redis, PGMQ) between workers in one call, not a job scheduler.

### U. Platform infrastructure

- Media nodes (SFU, SIP bridge, FreeSWITCH) need host networking or wide UDP port ranges and a public IP per node. They do not fit plain HTTP load balancers.
- Region placement: put the SIP bridge and SFU in the same region as the carrier POP and the agent worker. For India, Mumbai or Hyderabad/Chennai regions; check where the CPaaS terminates media. Cross-region hops add 50-150 ms each way (rule of thumb, measure it).
- Concurrency per worker is CPU-bound for local VAD/turn models and network-bound when STT/LLM/TTS are remote. Measure calls per vCPU at p95 latency, then set the load threshold, not a fixed count.
- Port maths: LiveKit SIP's default 10000 RTP ports in range 10000-20000 caps calls per node well above CPU limits; firewall rules must still match.

### V. Reliability and operations

- Media watchdogs exist in code: no-RTP timeouts in `livekit_sip` (15 s), idle pipeline timeout in Pipecat (300 s). Keep them and alert on them.
- Graceful drain is first-class in LiveKit agents and LiveKit SIP (`pkg/sip/draining_port.go`). Deploys must never kill live calls.
- Canary for media changes: the jitter buffer probability knob in `livekit_sip` is a model for percentage rollouts of risky media settings.
- SIP troubleshooting: HOMER (AGPL) captures SIP/RTCP. Kamailio can sit in front of many media nodes as a SIP load balancer (GPL).

### O. Compliance (India context, generic)

- TRAI amended the TCCCPR 2018 in Feb 2025. Promotional calls use the **140** series. Service and transactional calls move to the **1600** series ([PIB, Feb 2025](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2102413&reg=48&lang=2); [TRAI regulation, 12 Feb 2025](https://www.trai.gov.in/sites/default/files/2025-02/Regulation_12022025.pdf)).
- TRAI says 1600xx is mandated for service/transactional calls by BFSI regulated entities and by government ([TRAI PR 91/2026](https://trai.gov.in/sites/default/files/2026-07/PR_No91of2026.pdf)). A Sept 2026 regulation notes DoT allotted a separate **160 lxx** series for other sectors, and that calls from these series cannot be flagged as spam ([TRAI regulation, 18 Sep 2026](https://www.trai.gov.in/sites/default/files/2026-09/Regulation_18092026.pdf)). Exact applicability to an AI caller: **to verify** with the CPaaS and a lawyer.
- Robocalls: TRAI papers state promotional robocalls should use 140 only, and service/transactional robocalls 1600 or another designated series ([TRAI consultation, Mar 2026](https://www.trai.gov.in/sites/default/files/2026-03/Draft_CP_13032026_0.pdf)).
- DLT registration of principal entities, headers and consent templates for commercial communication: required under TCCCPR; exact steps for voice: **to verify** (not fetched here).
- Recording disclosure / AI disclosure on calls: **to verify**. No official source fetched. Treat "announce recording and AI at call start" as the default until confirmed.
- Inbound-only citizen-initiated calls are a different case from outbound commercial calls. Keep outbound dialling off until this is checked.

## 3. Reference architecture options

| Option | Path | Good | Bad |
|---|---|---|---|
| A. Browser-only WebRTC (peer-to-peer or small WebRTC to one bot server) | Browser ↔ bot process (e.g. Pipecat small WebRTC transport) | Fewest moving parts; browser AEC; lowest cost; easy local dev | No PSTN; scaling is one bot per server connection with your own dispatcher; NAT needs TURN anyway; weak reconnect |
| B. SFU + agent worker | Browser/mobile ↔ SFU (LiveKit) ↔ agent worker joins the room | Built-in dispatch, load-based availability, drain, warm pool; good reconnect in client SDK; recording via Egress; multi-party (human takeover) is natural | More infra (SFU, Redis, TURN); UDP ports and public IPs; vendor lock to SFU protocol unless abstracted |
| C. PSTN via SIP trunk → SFU | Carrier/CPaaS SIP trunk ↔ SIP bridge (livekit/sip, or Asterisk/FreeSWITCH) ↔ SFU ↔ agent worker | Same agent code for web and phone; SIP REFER transfer, DTMF, warm transfer; carrier choice | Need an Indian SIP trunk with the right number series; SIP ops (NAT, codecs, TLS/SRTP); narrowband audio; GPL/MPL licences if you pick Asterisk/FreeSWITCH |
| D. PSTN via CPaaS media stream WebSocket | CPaaS (Exotel, Plivo, Twilio) ↔ WSS ↔ bot server (Pipecat serializer) | Fastest to a phone number in India; CPaaS owns numbering, DLT and recording; simple JSON protocol | Extra hop latency; TCP head-of-line blocking; per-provider protocol; transfer and AMD depend on the provider; you build dispatch and drain; bot servers must be reachable from the public internet |

Hybrids are common: B for web plus D for phone, behind one transport-neutral agent core.

## 4. Concepts our blueprint is missing (generic)

1. **Transport adapter contract.** One interface per transport: sample rate in/out, encoding, `clear`/flush for barge-in, `mark` for played-audio acknowledgement, DTMF in/out, hang-up, transfer. Every CPaaS differs.
2. **Played-audio truth.** Use `mark` / `MEDIA_MARK_PROCESSED` / playback events to know what the caller actually heard. Truncate the bot transcript at that point after an interruption.
3. **Job dispatch and availability.** Worker registration, accept/reject per job with a timeout, load threshold, and a "full" state.
4. **Warm pool sizing tied to load.** Idle processes shrink as load rises (LiveKit formula). Cold start is a capacity design, not a tuning afterthought.
5. **Drain contract.** SIGTERM stops new jobs; running calls finish; pod grace period ≥ max call length; deploy tooling respects it.
6. **Media watchdogs.** First-packet timeout, no-RTP timeout, idle pipeline timeout, each with a reason code in call records.
7. **Call disposition codes.** Human answered, machine, voicemail beep, no answer, busy, failed, transferred (cold/warm), caller hung up, agent hung up, timeout.
8. **AMD as a staged decision.** Energy/tone filter first, then STT classifier, with timeouts and an "uncertain" state. Language-specific greetings need their own test set.
9. **Transfer semantics.** Cold (REFER) vs warm (dial, brief, merge) vs CPaaS-side transfer; what happens to recording and the transcript after transfer; a NOTIFY/outcome check.
10. **DTMF as a first-class input.** For PINs, menu fallback and noisy lines; RFC 4733 vs in-band; mask DTMF in logs.
11. **Numbering and caller-ID rules per country.** Number series, DLT/consent registration, calling hours, DND lists, as a compliance gate before any outbound dial.
12. **Recording source of truth.** One tap point, one consent announcement, one retention policy.
13. **Codec and bandwidth policy.** Narrowband vs wideband per path; resample only at edges.
14. **Network placement map.** Carrier POP, SIP bridge, SFU, worker and model endpoints per region, with measured RTT.
15. **Client resilience spec.** Retry schedule with jitter, resume vs full rejoin, tap-to-start audio, device change, page hide/freeze, mobile background rules.
16. **Licence gate for telephony components.** GPL (Asterisk, Kamailio, Janus), MPL (FreeSWITCH) and AGPL (mod_audio_stream, HOMER) need a decision before shipping a modified build or offering a hosted service.
17. **Flow control on media sockets.** Back-pressure (`MEDIA_XOFF`/`XON` in Asterisk) and buffer caps so a slow bot does not build seconds of latency.
18. **SIP observability.** SIP Call-ID as the cross-system correlation key in every log and trace (Pipecat SIP transport already carries `sipCallId`).
