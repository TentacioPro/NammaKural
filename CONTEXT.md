# CONTEXT — NammaKural (*நம்ம குரல்*)

Updated: `2026-11-29` · Branch: `voice/grievance-e2e-flow-v1` (v2 work: `ovd/v2-base`) · Stack: FastAPI (`backend/` + `api/index.py` Vercel `bom1`) + Pluggable Bharat State Packs (`state_packs/`) + 6-State FSM + RapidFuzz + Redis/Memory `SessionStore` + Sarvam `saaras:v4`/`bulbul:v2` & `edge-tts` + Vite/React/TS SPA (`frontend/`: `/`, `/debug`, `/traces`, `/telemetry`)

## Now
- **Resume from [the product-direction session handoff](docs/handoff/2026-11-29-product-direction-session.md).** Earlier: [live-testing handoff](docs/handoff/2026-11-29-live-testing-session.md) (harness procedure), [v2 rebuild handoff](docs/handoff/2026-11-29-v2-rebuild-session.md) (background).
- **Next, in parallel:**
  - (a) hand `handoff/nammakural-v4-agent-context.zip` + `PROMPT_ITERATION_6.md` to the coding agent (build 5 → 6);
  - (b) a **new UI session** ports the Theru studio and citizen screens into the OVD `frontend/`, wired to the iteration 6 API contract, real data only;
  - (c) the owner reruns the 10 live calls on build 5.
- **Iteration 6 order (by return):** F data packs (W1) → G post-call engine (W4) → H contract-driven intake (W2) → I location pipeline (W3) → J API and platform (W6) → K measurement (W7). Acceptance: 16 [routing golden cases](docs/build/bundle/routing_golden_cases.jsonl) + live golden 20/20 + compose smoke test.
- **Product direction:** [PRODUCT_READINESS](docs/architecture/PRODUCT_READINESS_2026-11-29.md) — workstreams W1–W9, limits, openings, reuse, other states.
- **Build 5 (29 Nov):**
  - its own gates pass: 51 tests, golden 35/35, live golden 20/20;
  - 0 of 79 concepts fully verified (74/254 criteria tested);
  - post-call: one global channel, `SBX` receipts marked VERIFIED, nothing really sent, no follow-up;
  - outside Chennai: district-level routing only.
- **Routing research (committed):**
  - [channels by district](docs/research/2026-11-29-tn-channels-by-district.md): 358 rows;
  - [intent to fields](docs/research/2026-11-29-tn-intent-to-fields.md);
  - [location from voice](docs/research/2026-11-29-tn-location-resolution.md);
  - raw captures in `evidence/research-raw/2026-11-29/` (git-ignored).
- **Mockup:** 26 screens, studio 09–25. Includes the Overview, per-turn call review, form controls, dropdowns, tooltips and the collapsible sidebar. Owner: good to go for now. [Console benchmark](docs/research/2026-11-29-voice-console-benchmark.md).
- **Round 2 closes 30 Nov 23:59 IST:**
  - fill the [deck](https://claude.ai/artifact/EA2gjg48xV4twpCKXYmV96) placeholders and export the PDF;
  - record the demo video (≤ 3 min, YouTube unlisted) of **this branch's** voice loop;
  - deploy;
  - submit the form with the repo, video and live links.
- **This branch:** Ward 103 pilot and conversation review done; pytest 125 passed, golden 35/35 (29 Nov). Bulbul v3 stays on the TTS API.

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
