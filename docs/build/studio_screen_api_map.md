# Studio screens 09–24 → real API (checked against build 4)

**Decision (owner, 29 Nov 2026):**
- The Theru studio goes into the agent's Open-Voice-Drafter studio (`frontend/`, React 18), once build 5 arrives. It doesn't go into this repo's `frontend/`.
- **Every screen shows real data only: no sample data or fixtures.** If a screen has no endpoint behind it, the build has to add that endpoint before the screen ships. Until then, the screen shows an honest empty state that says what's missing.

The routes are from `backend/api/routes_studio.py` (prefix `/v1/studio`) and `backend/api/app.py` in build 4. Check them again on build 5 before porting: the agent may have renamed or added routes. Build 4 already ships `frontend/src/styles/theru.css` and `design-system/tokens.css`, so compare those with the mockup tokens first.

| # | Screen | Build 4 endpoints | Missing for real data |
|---|---|---|---|
| 09 | Live calls | `/sessions/history`, `/diagnostics/{sid}`, `/hitl/{sid}/takeover`, `/hitl/{sid}/handback` | **A list of active sessions** (stage, draft revision, seal state, signal). Per-turn waterfall: end of turn → STT → orchestrator → TTS first chunk → browser playback (`/v1/telemetry/playback` is write-only). Flags for English in speech, interruptions and mute |
| 10 | Case queue | none | **`GET /cases`**: case id, issue, place words, route (office), status, outbox state |
| 11 | Case detail | `/memory/{sid}`, `/diagnostics/{sid}` | **`GET /cases/{id}`**: formal petition, routing evidence, dispatch with a receipt or an honest pending or handoff state, and the audit trail |
| 12 | Pipeline | `/agent/config`, `/config/domains`, `/ops/state`, `/ops/probes` | Stage health over the last 24 h (per-stage error and latency counts) |
| 13 | Conversation flow | `/config/domains`, `PUT /config/{domain}`, `/config/revisions` | none expected; check that the slot graph is a config domain |
| 14 | Prompts & voice | `/agent/config`, `/config/{domain}` | The lexicon and spoken-line keys (`display_text`/`tts_text`) as editable config |
| 15 | Knowledge | `/vocab`, `/vocab/train` | Evidence per proposed meaning (which calls it was heard in) |
| 16 | Safety & privacy | `/config/{domain}`, `/lab/safety` | none expected |
| 17 | Tools & integrations | `/tools/state`, `/tools/mcp`, `/tools/mcp/call`, `/tools/mcp/approve/{id}`, `/tools/webhook`, `/tools/subagent` | Run counts per tool |
| 18 | Playground & debugger | `/ws/voice/{sid}`, `/diagnostics/{sid}`, `/memory/{sid}`, `/lab/*` | none expected |
| 19 | Simulator & evals | `/qa/run`, `/lab/eval-gate`, `/improve/run`, `/improve/history` | Golden results per case with `unchecked` counts (E4) |
| 20 | Call review & feedback | `/sessions/history`, `/feedback/flag`, `/qa/promote/{sid}`, `/analytics/rubric` | **Per-turn audio playback**: consented, retained per policy, never in git (I4). Promote writes the `live_golden_cases.jsonl` schema (C77) |
| 21 | Quality & cost | `/ops/cost`, `/analytics/post-call`, `/v1/telemetry/summary`, `/metrics` | STT seconds sent vs speech (L3), TTS characters per call, agent talk time vs call time (L30), gate status |
| 22 | Coverage | `/ops/audit-65` (concept audit only) | **Coverage by district**: local bodies verified, departments, channels, mode (from the statewide resolver data) |
| 23 | Releases | `/config/revisions`, `/config/restore/{rev}`, `/ops/rollback` | A draft vs production diff and the rollout state |
| 24 | Ops & providers | `/ops/state`, `/ops/probes`, `/ops/providers`, `/ops/controls` | `/ops/providers` must **swap the real adapter objects**, not only config (build 4 bug). Pace controls (read-back 0.95, normal 1.1). An incidents log |

**Screens that need new backend work:** 09, 10, 11, 20, 21 and 22, in that order. 10 and 11 need it most: without a case API the operator can't see a case at all. The missing endpoints go into the next iteration prompt if build 5 doesn't add them.
