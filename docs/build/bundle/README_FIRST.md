# NammaKural v4: agent context bundle

## How to use
**Continuing from build 5 (the current state):** unzip over the build-5 repository, so the research lands in `reference/research/` and the new golden cases in `golden/`. Then paste `PROMPT_ITERATION_6.md`. A separate UI team owns `frontend/` this iteration.

**Starting fresh from Open-Voice-Drafter:**
1. Unzip this bundle at the **root of the Open-Voice-Drafter repository**, overwriting `AGENTS.md` and `PRODUCT.md`.
2. Put `SARVAM_API_KEY=...` in `.env`. It is never committed. Without it, the live audio gates report "skipped" and the release gate does not pass.
3. Open the coding agent in the repository and paste everything inside `PROMPT.md`.
4. When it finishes, zip the repository and hand it back for review.

## What's inside
| Path | Purpose |
|---|---|
| `PROMPT.md` | The full prompt (corrections for build 2, M0′ and M1′) |
| `PROMPT_ITERATION_4.md` | The follow-up prompt for build 3: defects D1–D9 in order (done) |
| `PROMPT_ITERATION_5.md` | The follow-up prompt for build 4: E1–E10 (desk review) + L1–L46 (10 live calls), milestones A–E, "90% gold" acceptance |
| `PROMPT_ITERATION_6.md` | The follow-up prompt for build 5, in order of return: F civic data packs (W1), G post-call engine (W4), H contract-driven intake (W2), I location pipeline (W3), J API and platform (W6), K measurement (W7); a frozen API contract for the UI team |
| `golden/routing_golden_cases.jsonl` | 16 routing and intake cases across districts; schema in `PROMPT_ITERATION_6.md`. Must fail on build 5 |
| `reference/research/` | Channels by district (358 rows), intent to fields (17 intents, 19 contracts), location resolution from voice |
| `reference/PRODUCT_READINESS.md` | Where build 5 stands, workstreams W1–W9, limits |
| `golden/live_golden_cases.jsonl` | 20 multi-turn cases written from the live failures; the schema is in `PROMPT_ITERATION_5.md`. Must fail on build 4, pass on build 5 |
| `harness/` | The live-call harness the owner tests with (Sarvam audio, stage tracing, call tester, latency waterfall). Your build must run in it with no workarounds |
| `reference/audits/open-voice-drafter-build4-live-trace.md` | Live findings L1–L46 with evidence, latency and the finding-to-concept map |
| `AGENTS.md` | Invariants I1–I7, honesty rules H1–H6, gates |
| `PRODUCT.md` | Goal, journey, **locked thresholds** |
| `design/DESIGN.md`, `design/nammakural-revamp.html` | The approved citizen app design ("Theru") |
| `concepts/CONCEPTS.acceptance.json` | 79 concepts with acceptance criteria and failure modes, to merge with the repo's `CONCEPTS.json` |
| `reference/nammakural/` | Read-only extracts of code that works (Sarvam STT/TTS, Tamil replies, issue and safety patterns, TN state pack, 35 golden cases, gap map) |
| `reference/kimi/` | Tamil number and date parsing |
| `reference/audits/` | Reviews of every earlier build, including the review of the last attempt |
| `data/civic/` | TN public channel catalog (16 routes, 24 sources, 38 district homepages) and the e-Sevai index (122 codes) |
| `build/` | The full milestone plan (M2–M6) and the OVD-specific notes |
| `MANIFEST.md` | The source of every file |

No secrets, real phone numbers or real citizen data are in this bundle.
