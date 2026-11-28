# CONTEXT — NammaKural (*நம்ம குரல்*)

Updated: `2026-11-29` · Branch: `voice/grievance-e2e-flow-v1` (v2 work: `ovd/v2-base`) · Stack: FastAPI (`backend/` + `api/index.py` Vercel `bom1`) + Pluggable Bharat State Packs (`state_packs/`) + 6-State FSM + RapidFuzz + Redis/Memory `SessionStore` + Sarvam `saaras:v4`/`bulbul:v2` & `edge-tts` + Vite/React/TS SPA (`frontend/`: `/`, `/debug`, `/traces`, `/telemetry`)

## Now
- **Resume from [the v2 session handoff](docs/handoff/2026-11-29-v2-rebuild-session.md).** It has the full state, every audit, the review procedure and open work.
- **v2 rebuild in progress** on [Open-Voice-Drafter](docs/audit/open-voice-drafter-eval.md). Branch `ovd/v2-base` (pushed, not merged) holds build 1, pinned dependencies and the first context bundle. Builds 2–4 were reviewed ([build 3](docs/audit/open-voice-drafter-build3-review.md), [build 4](docs/audit/open-voice-drafter-build4-review.md)), but their zips (in Downloads) are not imported yet.
- **Build 4 reviewed and live-tested (29 Nov).** Desk review: [E1–E10](docs/audit/open-voice-drafter-build4-review.md). Live calls with real Sarvam audio (10 owner calls, 76 turns; **0 of 10 produced a fully correct complaint**): [L1–L46](docs/audit/open-voice-drafter-build4-live-trace.md). Blockers: static instead of speech (MP3 played as PCM); no interrupting by voice; made-up streets; Madurai routed to Chennai Adyar; "சரி சரி" seals; no ending; corrections overwrite the complaint; voice cases never dispatched. Browser-measured end of speech → you hear it: median 1,327 ms, p90 1,698. Evidence (audio, traces, transcripts, db) in `evidence/live-calls/2026-11-29-build4/` (gitignored).
- **Waiting on build 5.** Give the agent `handoff/nammakural-v3-agent-context.zip` (38 files) and `PROMPT_ITERATION_5.md`: E1–E10 + L1–L46 in milestones A (audio) → B (routing) → C (dialogue) → D (post-call) → E (citizen mic). It has 20 live golden cases that must fail on build 4, the live harness, and the "90% gold" acceptance (≥9/10 fully correct live calls). Review build 5 with a desk review **and** the 10 live calls. Then revamp the operator console (studio 09–24) before build 6.
- **Round 2 deck drafted:** [12-slide Slides artifact](https://claude.ai/artifact/EA2gjg48xV4twpCKXYmV96). Placeholders left: yearly complaint volume, team name, YouTube and live links. Export the PDF from Share › Export.
- **Design "Theru":** [frontend/mockups/nammakural-revamp.html](frontend/mockups/nammakural-revamp.html). Citizen screens 01–08 are **approved**. The operator studio (09–24) is a proposal that needs validation passes and owner tweaks before it becomes code.
- **Round 2 closes 30 Nov 23:59 IST:** the demo video, PDF deck and submission are still open. Decide whether to demo this branch's working Tamil voice loop or v2.
- Earlier status of this branch: [Ward 103 pilot](specs/012-gcc-streetlight-pilot/SPEC.md) and [conversation review](specs/013-civic-conversation-review/SPEC.md) are done. On 28 Nov: pytest 125 passed (Playwright excluded); golden gate 34/35 (`gcc-streetlight-correction-and-hazard` turn 1 fails).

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
