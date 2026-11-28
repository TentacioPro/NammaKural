# Round 2 pitch deck (source)

The live deck is a private Slides artifact: <https://claude.ai/artifact/EA2gjg48xV4twpCKXYmV96>. Export the PDF from Share › Export, and share it before anyone else can open it.

This folder is a copy of its source files (`project/deck.json`, `project/deck.css`, `project/slides/*.html`) as published on 29 Nov 2026 (version `1795893983-1db4`), kept so the deck can be rebuilt or edited without the artifact.

## Structure (12 slides, 4 required sections)
| Section | Slides |
|---|---|
| 1. Problem and solution | cover, problem (six portals), solution (speak once → petition slip), today (125 tests, 35/35 golden; works now / not yet) |
| 2. Who and how many | who (four groups of people), howmany (7.2 crore, 38 districts, 200 wards, [__] complaints a year) |
| 3. Dependencies and fallbacks | deps (a plan B per part), guardrails (no logins, OTPs or CAPTCHAs; double உறுதி; P0 first), cost (about ₹1–2 per call, estimate) |
| 4. Launch plan | launch (Ward 103 → Chennai → Tamil Nadu → partner API), metrics (quality gates from PRODUCT.md), close |

Look: Theru palette in hex (neem `#145F54`, turmeric stamp `#E0A526`), Anek Tamil and Mukta Malar, with speaker notes on every slide.

## Placeholders still to fill before export
- `howmany`: yearly complaint volume (needs a published GCC or CM Helpline figure).
- `cover`, `close`: team name.
- `close`: YouTube demo link and the optional live link.

## What it describes
The slides describe the **current branch's** working Tamil voice loop (`voice/grievance-e2e-flow-v1`): pytest 125 passed and golden 35/35, re-run on 29 Nov. They don't describe the v2 OVD builds. Build 4's live calls showed v2 isn't demo-ready (`docs/audit/open-voice-drafter-build4-live-trace.md`).
