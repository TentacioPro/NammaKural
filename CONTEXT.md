# CONTEXT — NammaKural (*நம்ம குரல்*)

Updated: `2026-11-29` · Branch: `voice/grievance-e2e-flow-v1` (v2 work: `ovd/v2-base`) · Stack: FastAPI (`backend/` + `api/index.py` Vercel `bom1`) + Pluggable Bharat State Packs (`state_packs/`) + 6-State FSM + RapidFuzz + Redis/Memory `SessionStore` + Sarvam `saaras:v4`/`bulbul:v2` & `edge-tts` + Vite/React/TS SPA (`frontend/`: `/`, `/debug`, `/traces`, `/telemetry`)

## Now
- **Resume from [the live-testing session handoff](docs/handoff/2026-11-29-live-testing-session.md)** (this session). Background, design and review procedure: [the v2 rebuild handoff](docs/handoff/2026-11-29-v2-rebuild-session.md).
- **Priority now: the operator console (Theru studio, screens 09–25 of [the revamp mockup](frontend/mockups/nammakural-revamp.html)) goes into the OVD studio once build 5 arrives, not into this repo's `frontend/` (owner, 29 Nov). Real data only, no sample data; the mockup now carries the 16 [console benchmark](docs/research/2026-11-29-voice-console-benchmark.md) proposals (new Overview screen); [the screen → API map](docs/build/studio_screen_api_map.md) lists what build 4 is missing (case list/detail, live sessions, per-turn audio, cost split, coverage). Validate on the ported screens. Citizen screens 01–08 are approved.**
- **The agent is building build 5** from `handoff/nammakural-v3-agent-context.zip` + `PROMPT_ITERATION_5.md`: E1–E10 + L1–L46 in milestones A (audio) → B (routing) → C (dialogue) → D (post-call) → E (citizen mic), 20 [live golden cases](docs/build/bundle/live_golden_cases.jsonl), the "90% gold" acceptance (≥9/10 fully correct live calls). When `open-voice-drafter (5).zip` arrives: desk review, then rerun the 10 live calls with the [live harness](docs/build/live_harness/README.md).
- **Build 4 (29 Nov):** desk review [E1–E10](docs/audit/open-voice-drafter-build4-review.md); live calls with real Sarvam audio [L1–L46](docs/audit/open-voice-drafter-build4-live-trace.md). **0 of 10 calls produced a fully correct complaint**; browser-measured latency median 1,327 ms. Evidence (89 WAVs, traces, transcripts, db) in `evidence/live-calls/2026-11-29-build4/` (gitignored, local only, I4).
- **Concepts:** `docs/build/CONCEPTS.json` has 254 criteria (C66–C79 filled; 17 "Live:" criteria). Build audits must map each test to a criterion.
- **Round 2 closes 30 Nov 23:59 IST.** The [deck](https://claude.ai/artifact/EA2gjg48xV4twpCKXYmV96) is drafted (source in `docs/round2/deck/`); fill its placeholders, export the PDF, record the ≤3 min video of **this branch's** voice loop (v2 isn't demo-ready), submit.
- **This branch:** [Ward 103 pilot](specs/012-gcc-streetlight-pilot/SPEC.md) and [conversation review](specs/013-civic-conversation-review/SPEC.md) done. Re-run on 29 Nov: pytest 125 passed (Playwright excluded), golden 35/35.
- **v2 branch:** `ovd/v2-base` (pushed, not merged) holds build 1; builds 2–4 aren't imported (optional).

## Standing Architectural Decisions
- **Voice UI Grammar:** Follow `microsoft/voice-agent` minimal Foundry canvas + `TentacioPro/azure-voice-live-agent` `AcousticOrb` state machine; never render multi-field government form walls upfront.
- **Voice Pipeline Choice:** Use **Hybrid Cascaded / ADK `LiveRequestQueue` (`Sarvam Saaras` codemix STT + deterministic Ward/Schema Router + `Sarvam Bulbul` Tamil TTS)** for production rural Tamil/Tanglish accent accuracy and auditability, with `Google ADK` / `Azure VoiceLive` swappable behind `providers.py`.
- **Portal Ethics & Access:** Public schemas only — only `GCC PGRS` (`gccservices.in/pgr/registercomplaints`) is fully open & anonymous on web; `CMWSSB`, `TWAD PUNAL`, `TANGEDCO`, `CM Cell 1100`, `TNPDS` have page-1 OTP/CAPTCHA gates -> bypass safely via official WhatsApp bots, `1100`/`cmcell@tn.gov.in`, and per-field copy cards.

## Entry Points & Links
- [AGENTS.md](AGENTS.md) · [DESIGN.md](DESIGN.md) · [TODO.md](TODO.md) · [LOG.md](LOG.md)
- [specs/INDEX.md](specs/INDEX.md) · [docs/architecture/VOICE_AGENT_ARCHITECTURE.md](docs/architecture/VOICE_AGENT_ARCHITECTURE.md)
- [DEPLOYMENT_AND_ECONOMICS.md](docs/architecture/DEPLOYMENT_AND_ECONOMICS.md) · [PRIVACY_REGULATORY_AND_CONSENT.md](docs/architecture/PRIVACY_REGULATORY_AND_CONSENT.md) · [PRODUCTION_RESILIENCE_EVALS_AND_CASE_STUDIES.md](docs/architecture/PRODUCTION_RESILIENCE_EVALS_AND_CASE_STUDIES.md) · [PAN_BHARAT_CIVIC_PORTALS_AND_MODELS.md](docs/architecture/PAN_BHARAT_CIVIC_PORTALS_AND_MODELS.md)
- [docs/TN_CIVIC_PORTALS.md](docs/TN_CIVIC_PORTALS.md) · [docs/DESIGN_TERMINOLOGY_AND_PORTAL_ACCESS_MATRIX.md](docs/DESIGN_TERMINOLOGY_AND_PORTAL_ACCESS_MATRIX.md)
- Archive note: Keep archival snapshots omitted until `CONTEXT.md > 120 lines` or `TODO.md > 150 lines` (trimmed `md-upkeep` mode).
