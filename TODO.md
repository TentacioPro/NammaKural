# TODO — NammaKural

Legend: `[ ]` open, `[x]` done (`- [x] ~~task~~ (YYYY-MM-DD, agent)`), `[~]` awaiting owner action. Context: [`CONTEXT.md`](CONTEXT.md).

## Objective: Round 1 Portal Submissions (`Cleared`)
- [x] ~~Cleared Round 1 (`Activity 01`, `02`, `03`) & verified live DOM schemas/OTP gates across 6 TN portals in `docs/TN_CIVIC_PORTALS.md` & `docs/ROUND1_SUBMISSIONS.md`~~ (2026-11-27, owner+antigravity)

## Objective: Round 2 Working Prototype (`Submit by 30 Nov 23:59 IST`)
- [x] ~~Build zero-key FastAPI backend (`backend/main.py`, `nlu.py`, `state.py`, `state_packs.py`, `agent_workflow.py`, `llm_bridge.py`, `tts_service.py`, `logger.py`) + `Dockerfile` + `docker-compose.yml` + `turnserver.conf`~~ (2026-11-27, antigravity)
- [x] ~~Deliver sunlit open-canvas Voice Agent UI (`index.html`: River-Ripple Orb, Call/Mute/Cut, 11 neural voices + Test Voice, Tanglish/தமிழ்/EN persona switch, GPS/attach/OTP/24h cooldown/Dual-Confirm HITL, Logs + Past Conversations modals)~~ (2026-11-27, antigravity)
- [x] ~~Fix Unsloth Gemma-4 `reasoning_effort=none` latency (`<0.5s` LLM), `Prabhat` Tamil `NoAudioReceived` fallback, synchronous gesture audio unlock & structured telemetry (`pytest 13 passed`, `impeccable []`, `0` Playwright errors/overflow)~~ (2026-11-27, antigravity)
- [x] ~~Build React + Vite + TypeScript SPA (`frontend/`: `/`, `/debug`, `/traces`, `/telemetry`), Vercel ASGI (`api/index.py`, `vercel.json` `bom1`), Redis/TTL `SessionStore`, `RapidFuzz` landmark ranking, Sarvam `saaras:v4`/`bulbul:v2` adapters & GCC PGRS dry-run packet (`backend/portal_bridge.py`) (`pytest 83 passed`, `eval_gate 31/31`, `impeccable []`)~~ (2026-11-27, antigravity)
- [ ] Verify end-to-end live mic STT (Tamil/Tanglish WebSpeech + `/api/stt`), natural back-and-forth turns, and barge-in with human voice in Chromium/Edge
- [ ] Start Docker Desktop and run fresh-clone smoke check `docker compose up --build` (FastAPI `8000` + `coturn` `3478`)
- [~] Build 4-section PDF Pitch Deck (drafted as a Slides artifact, https://claude.ai/artifact/EA2gjg48xV4twpCKXYmV96, source in `docs/round2/deck/`; fill placeholders, then export the PDF) (`Problem+Solution`, `Who/How Many`, `Dependencies/Fallback`, `Launch Plan`) via `open-design` / HTML->PDF
- [ ] Record <=3 minute unlisted/public YouTube demo video (live Tanglish/Tamil voice call -> Ward lookup -> Dual-Confirm HITL -> Portal card)
- [ ] Final single submission on Scaler Round 2 portal (GitHub + YouTube + PDF + optional live link) before `30 Nov 23:59`

## Objective: Voice Quality, Dialect Accuracy & Eval Hardening (`Specs 001–005`)
- [x] ~~`001-foundry-orb-ui`: Minimal Foundry Voice Orb canvas, call timer, `Talk to interrupt`, mute/cut, runtime attach, GPS modal & HITL seal in `index.html`~~ (2026-11-27, antigravity)
- [ ] `002-hybrid-voice-gateway`: Swap in optional `google-adk` `LiveRequestQueue` + Sarvam `Saaras`/`Bulbul` production adapters behind `backend/` interface per [`specs/002-hybrid-voice-gateway/SPEC.md`](specs/002-hybrid-voice-gateway/SPEC.md)
- [x] ~~`003-accent-tanglish-nlu`: Normalize regional and Tamil-transliterated complaints, benchmark 31 routing cases, and retain issue and place in session-scoped complaint slots~~ (2026-11-27, codex)
- [x] ~~`004-vad-turn-taking`: Ignore backchannels, allow two seconds for short incomplete fragments, and cancel pending workflow and speech when the citizen interrupts~~ (2026-11-27, codex)
- [ ] `005-telemetry-self-improve`: Export OpenTelemetry spans + HITL correction-diff feedback loop & fault-injection evals per [`specs/005-telemetry-self-improve/SPEC.md`](specs/005-telemetry-self-improve/SPEC.md)
- [x] ~~`006-3tier-engine-and-tamil-tts`: Implement 3-tier auto-detect engine (`offline_fsm`/`cloud_api`/`local_gpu`), `display_text` vs `tts_text` Tamil Unicode split (`rate="+6%"`), `P0` life-safety tier, Sarvam `saaras:v4`, and two-turn HITL guard per [`specs/006-3tier-engine-and-tamil-tts/SPEC.md`](specs/006-3tier-engine-and-tamil-tts/SPEC.md)~~ (2026-11-27, codex+antigravity)
- [x] ~~`007-universal-a11y-civic-ui`: Overhaul `index.html` + `DESIGN.md` to WCAG 2.2 AA+ high-contrast palette, `140x140px` tactile orb, `56px` 3-button dock, Engine Mode Pill, and collapsed `<640px` drawer per [`specs/007-universal-a11y-civic-ui/SPEC.md`](specs/007-universal-a11y-civic-ui/SPEC.md)~~ (2026-11-27, codex+antigravity)
- [x] ~~`008-tdd-eval-gate-and-analytics`: Add `analytics/golden_cases.jsonl`, `eval_gate.py`, `analyze_logs.py`, and `tests/test_a11y_playwright.py` per [`specs/008-tdd-eval-gate-and-analytics/SPEC.md`](specs/008-tdd-eval-gate-and-analytics/SPEC.md)~~ (2026-11-27, codex+antigravity)

## Objective: v2 rebuild on Open-Voice-Drafter (`ovd/v2-base`; detail in [v2 handoff](docs/handoff/2026-11-29-v2-rebuild-session.md) and [live-testing handoff](docs/handoff/2026-11-29-live-testing-session.md))
- [x] ~~Audit the 65-concept tree map, the Kimi stack and OVD builds 1–3; write the build kit, context bundle and iteration 4 prompt~~ (2026-11-29, claude)
- [x] ~~Design "Theru": citizen app 01–08 approved; operator studio 09–24 proposed~~ (2026-11-29, claude)
- [x] ~~Review build 4 (`open-voice-drafter (4).zip`) against D1–D9, write the build 4 review, the next iteration prompt, and rebuild the bundle~~ (2026-11-29, claude)
- [x] ~~Live-test build 4 with real Sarvam audio: launcher, tracer and Theru call tester (`docs/build/live_harness/`); 6 owner calls traced; findings L1–L38 in `docs/audit/open-voice-drafter-build4-live-trace.md`~~ (2026-11-29, claude)
- [x] ~~Map live findings to concepts; add acceptance criteria for C66–C79 and 17 "Live:" criteria to `docs/build/CONCEPTS.json`~~ (2026-11-29, claude)
- [x] ~~Owner: speak calls 7–10 (correction, interruption, no headphones with noise, English plus phone digits) in `/tester`; traced as L39–L46~~ (2026-11-29, owner+claude)
- [x] ~~Rewrite `PROMPT_ITERATION_5.md` to cover E1–E10 + L1–L46 and the 90% gold live acceptance; add 20 live golden cases, the harness and the live trace to the bundle~~ (2026-11-29, claude)
- [x] ~~Rename the agent bundle to `handoff/nammakural-v3-agent-context.zip`; save deck source (`docs/round2/deck/`), harness tools and this session's handoff~~ (2026-11-29, claude)
- [x] ~~Benchmark Sarvam and ElevenLabs consoles; add 16 proposals, form controls, dropdowns, tooltips and a collapsible sidebar to the mockup (26 screens)~~ (2026-11-29, claude)
- [x] ~~Desk-check build 5 (51 tests, golden 35/35, live golden 20/20) and audit its post-call path~~ (2026-11-29, claude)
- [x] ~~Research channels per district, intent to fields, and location from voice; write PRODUCT_READINESS, PROMPT_ITERATION_6, 16 routing golden cases and the v4 bundle~~ (2026-11-29, claude)
- [x] ~~Build the generic full-stack voice blueprint (253 concepts, 539 criteria), audit build 5 against it, survey ~30 open repos~~ (2026-11-29, claude)
- [x] ~~Owner: decide the build 6 runtime~~: LiveKit Agents, own studio, new repo (2026-11-29, owner)
- [ ] Hand `handoff/nammakural-v4-agent-context.zip` + `PROMPT_ITERATION_6.md` to the coding agent
- [ ] New UI session: port the Theru studio and citizen screens into the OVD `frontend/`, wired end to end to the iteration 6 API contract (real data only); gate on impeccable `[]` + Playwright 0 errors/overflow at 3 widths
- [ ] Owner: rerun the 10 live calls on build 5 in the harness (90% gold bar); trace as L47+
- [ ] Review build 6: desk review, then rerun the 10 live scenarios in the harness against the 90% gold bar (blockers first: L1/L2 audio, L17 voice interruption, E1/L9/L22 routing, E2/L11 seal, L32 correction overwrite, L15/L33–L35 dispatch); write the build 5 review and live trace (evidence under `evidence/live-calls/<date>-build5/`), then the next prompt
- [ ] Add the missing coverage: more speakers (a woman, an older person, a rural accent), two issues in one call, out-of-scope requests, consent withdrawal, repeat within 24 h, long silence, network drop, two calls at once, phone line
- [ ] Import builds 2–4 into `ovd/v2-base` as commits, if the owner wants the history
- [x] ~~Commit and push this session's docs, mockup and bundle zip on `voice/grievance-e2e-flow-v1`~~ (2026-11-29, claude)

## Objective: v6 studio on LiveKit ([nammakural-studio](https://github.com/TentacioPro/nammakural-studio); [handoff](docs/handoff/2026-11-29-v6-livekit-studio-session.md))
- [x] ~~Build v6: LiveKit worker + Sarvam + Silero, civic and helpline agents, studio API/UI, post-call worker (Dograh patterns), fail-closed auth, compose, CI, coverage view; voice probes, evals, UI gates; public repo pushed, CI green~~ (2026-11-29, claude)
- [ ] Owner: one real voice call per agent in Chrome (studio → Agents → Test → Start voice call); review it in Calls
- [x] ~~Civic agent end to end: live draft card, screen consent/confirm (I2), seal near-miss repair, bilingual petition generator; sealed by voice over LiveKit~~ (2026-11-29, claude)
- [ ] WER on short Tamil answers (உறுதி, ஆமா) with real voices; Sarvam keyterms need saaras:v4 (dropped a lone "ஆமா")
- [ ] Deploy v6 (public IP or TURN + TLS for LiveKit) and link it in the submission
- [ ] Caller audio recording via LiveKit egress (consent-gated), browser playback clock, Postgres, TURN
- [ ] Port iteration 6 milestones F–K onto v6 (data packs, IMAP + SLA, contract intake, location, WER)
- [ ] Optional: add SARVAM_API_KEY as a GitHub repo secret so CI runs the 3 live helpline LLM cases
- [ ] Assess the remaining ~160 blueprint concepts in `coverage/assess.py`

## Objective: Product workstreams (detail in [PRODUCT_READINESS](docs/architecture/PRODUCT_READINESS_2026-11-29.md))
- [ ] W1: load the researched channels, fields and places as reviewed, versioned data (iteration 6, milestone F)
- [ ] W2: ask only what the chosen channel needs, switching to typing, a map pin or a photo where speech is weak (iteration 6, H)
- [ ] W3: the location pipeline from the research (iteration 6, I)
- [ ] W4: a real post-call engine with honest states and follow-up (iteration 6, G)
- [~] W5: delivery partners (owner, not code): sending identity, WhatsApp Business approval, one corporation pilot
- [ ] W6: platform and API (iteration 6, J: Postgres, worker, auth, API contract, compose)
- [ ] W7: WER and cost measurement (iteration 6, K)
- [ ] W8: porting the studio (UI session)
- [ ] W9: privacy and consent (DPDP review, mandate wording, retention, deletion)

Limitations to state plainly:
- We don't control whether a complaint gets resolved; the office does.
- No channel publishes an API we could file through, so email with the citizen's consent, and handing the citizen a pre-filled form, are the realistic routes.
- Contact data goes stale; the municipal email list dates from April 2023.
- Village names and Tamil place names are sparsely covered in the open data.
- Elderly, rural and phone-line speech is untested.
- Running cost per call needs a funder.
- Scheme names change with governments.
- Fake or mass complaints can be reduced, not stopped.
