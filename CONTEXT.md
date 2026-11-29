# CONTEXT — NammaKural (*நம்ம குரல்*)

Updated: `2026-11-29` · Branch: `voice/grievance-e2e-flow-v1` (v2 work: `ovd/v2-base`) · Stack (v6, separate repo): LiveKit Agents + Sarvam + own studio · Stack (this repo): FastAPI (`backend/` + `api/index.py` Vercel `bom1`) + Pluggable Bharat State Packs (`state_packs/`) + 6-State FSM + RapidFuzz + Redis/Memory `SessionStore` + Sarvam `saaras:v4`/`bulbul:v2` & `edge-tts` + Vite/React/TS SPA (`frontend/`: `/`, `/debug`, `/traces`, `/telemetry`)

## Now
- **Resume from [the v6 studio handoff](docs/handoff/2026-11-29-v6-livekit-studio-session.md).** v6 lives in a new public repo, [TentacioPro/nammakural-studio](https://github.com/TentacioPro/nammakural-studio) (`D:/nammakural-studio`; its own MD system: AGENTS.md → CONTEXT.md → TODO.md → LOG.md → specs/). Earlier: [product direction](docs/handoff/2026-11-29-product-direction-session.md), [live testing](docs/handoff/2026-11-29-live-testing-session.md).
- **v6:** LiveKit Agents 1.9 (self-hosted) + Sarvam streaming STT/TTS + Silero; our own studio (versions, publish gate, calls, evals, post-call, blueprint coverage); civic agent (build 5 core, no LLM) and helpline agent (LLM, retrieval + number check). One `docker compose up --build`; CI green.
- **Verified** (synthetic voice probe + evals): civic call **sealed by voice + screen** over LiveKit, bilingual petition, SENT (sandbox); barge-in ~0.85 s; server reply p50 707 ms / p90 1359 ms; civic golden 22/22, consent 6/6, e2e 6/6, helpline 13/13 (×2). Blueprint: civic 52 / helpline 42 of 253 verified (build 5: 0).
- **Not yet:**
  - STT on short Tamil words is weak (Sarvam: உறுதி → உன்னோடி), so the seal uses screen + one spoken word; an owner voice call;
  - no Tamil turn model exists (LiveKit, Smart Turn);
  - no audio recording, TURN/TLS, Postgres or deploy; iteration 6 F–K not started on v6.
- **Map:** the [voice agent blueprint](docs/research/voice-blueprint/README.md) (253 concepts, 539 criteria). v6 replaces the OVD runtime; iteration 6 milestones F–K and the API contract still apply.
- **Round 2 closes 30 Nov 23:59 IST (owner):** deck placeholders ([deck](https://claude.ai/artifact/EA2gjg48xV4twpCKXYmV96)); ≤3 min demo (studio → civic → Test → voice call); deploy; submit the form. Present v6 as the prototype and the blueprint as the plan.
- **Unchanged:** [channels](docs/research/2026-11-29-tn-channels-by-district.md), [intent to fields](docs/research/2026-11-29-tn-intent-to-fields.md), [location](docs/research/2026-11-29-tn-location-resolution.md), mockup (26 screens), [PRODUCT_READINESS](docs/architecture/PRODUCT_READINESS_2026-11-29.md).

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
