# Session handoff: console benchmark, build 5, routing research and product direction (29 Nov 2026)

This session continued from `docs/handoff/2026-11-29-live-testing-session.md`. That file still holds the live-testing procedure. This file records everything done since, and where to pick up.

## 1. Resume here
1. **Give the coding agent `handoff/nammakural-v4-agent-context.zip`** with `PROMPT_ITERATION_6.md`, unzipped over the build-5 repository. Build 6 will come back as `open-voice-drafter (6).zip`.
2. **In parallel, start a separate UI session** (the owner's plan): port the Theru studio and citizen screens into the OVD `frontend/`, end to end, wiring every screen to the **API contract** in `PROMPT_ITERATION_6.md`. Real data only; a screen whose endpoint doesn't exist yet shows an honest empty state that names the missing endpoint. The agent doesn't touch `frontend/` this iteration. Suggested setup for that session:
   - branch from `ovd/v2-base`;
   - import build 5 from `C:\Users\Abishek\Downloads\open-voice-drafter (5).zip` as one commit;
   - do the UI work on top;
   - gate on `impeccable detect --json` = `[]` and Playwright at 1440/768/390 px.
3. **Build 5 still needs its live rerun:** the 10 owner calls in the harness, against the 90% gold bar. Procedure: live-testing handoff, section 5.
4. **Round 2 closes 30 Nov 23:59 IST:**
   - fill the deck placeholders and export the PDF;
   - record a demo video of 3 minutes or less, upload it to YouTube unlisted;
   - deploy;
   - put the repo, video and live links in the submission form.

   Present the voice loop as a working prototype, and the research and studio design as the product plan.

## 2. Operator console: benchmark and mockup
- `docs/research/2026-11-29-voice-console-benchmark.md` compares the Sarvam Voice Agents and ElevenLabs Agents consoles (about 60 public doc pages) with our studio. The biggest gap was no single-glance Overview. It led to 16 proposals.
- All 16 are in `frontend/mockups/nammakural-revamp.html`, now **26 screens**; studio screens are 09–25:
  - a new **Overview** (tiles with thresholds, call funnel, failure reasons with finding codes, latency by stage, alerts, providers);
  - **Calls** with a Live / All toggle;
  - **Call review** as one card per turn (waveform, script and confidence, timing waterfall, slot changes, promote to golden case);
  - speech budget and p50/p90/p99;
  - test kinds with repeat runs;
  - traffic on the flow graph;
  - a canary comparison;
  - a live adapter swap with probe;
  - pace controls and alert rules;
  - listening and language panels;
  - STT key terms;
  - system tools;
  - checks before speech;
  - retention and PII masking;
  - playground test modes.
- The owner also asked for these, now added:
  - themed form controls;
  - dropdown menus (keyboard, Escape, outside click);
  - tooltips (hover and focus);
  - a **collapsible studio sidebar** remembered across screens;
  - a controls panel on the design-system screen.
- Gates: `impeccable` `[]`; Playwright on 26 screens × 3 widths with 0 errors and 0 overflow, plus dropdown, tooltip and collapse checks. A pre-existing 16 px citizen overflow at 390 px was fixed.
- The owner considers the mockup good to go for now. The figures in it are sample data and labelled as such.
- **Decision:** the studio is ported into the OVD studio (not this repo's `frontend/`) with real data only. `docs/build/studio_screen_api_map.md` maps each screen to build 4's routes; the iteration 6 API contract supersedes it.

## 3. Build 5 (`open-voice-drafter (5).zip`)
- Desk check (extract and venv in the session scratch folder on C:, safe to delete):
  - 51 tests OK, 2 skipped without a key;
  - golden 35/35;
  - live golden 20/20.
- Concept audit: 79 concepts and 254 criteria; 74 criteria tested; **0 concepts fully verified**, 71 partial, 8 need live keys.
- Post-call:
  - sealed voice cases reach the outbox, but it runs **inside the turn handler**;
  - delivery uses **one global channel**;
  - sandbox modes **invent `SBX-…` receipts marked VERIFIED**;
  - there's no real email, WhatsApp or SMS, and no reading of replies, status loop or citizen updates.

  The studio shows post-call only as a JSON dump and a "Flush Outbox" button.
- Routing: outside Chennai, build 5 resolves to the district plus one assumed local body (23 corporations and 15 municipalities, one per district) and sends everything to the CM Cell email. Kumbakonam isn't found. "Gandhipuram → Ward 32, road CB-3210" claims to be verified, but no source backs it.
- Turn-taking:
  - the speech detector is energy-based, and end of turn is rule-based (no model);
  - wait times per answer type and backchannel words are in YAML, not tunable in the UI;
  - there's no WER;
  - the production compose starts Postgres, but the app uses SQLite.
- Bulbul v3 end of life (30 Nov 2026) applies to Sarvam's hosted Voice Agents only. **The TTS API keeps v3.** The successor is `bulbul:v4-flash`, with different speaker names. This branch, build 5 and the harness use `bulbul:v3` with `kavitha`, so nothing breaks.

## 4. Routing research (committed)
Three notes and two draft JSONs in `docs/research/`, checked against official sources on 29 Nov:
- **Channels by district:** 358 rows.
  - All 38 Collectorate emails, from a stored list; the pattern is irregular, so never build an address.
  - All 25 corporations, 133 municipal commissioner emails, the Town Panchayats directorate and zones, and 16 departments.
  - By how the agent may use them: 221 `submit_with_mandate`, 20 `prefilled_handoff`, 117 `tell_citizen`.
- **Intent to fields:** 17 intents × 5 area types → department → channel. Full field contracts for GCC (legacy form), Coimbatore, TNPCB and PUNAL; partial for the rest.
- **Location from voice:** the pipeline (key terms, verbatim place words, transliteration plus Tamil sound keys, district first, ward polygons or LGD, abstain and ask), datasets and licences. Ward polygons exist only for Chennai, Coimbatore and Tiruchirappalli. LGD sits behind a CAPTCHA.
- Raw page captures (24 MB) are in `evidence/research-raw/2026-11-29/` (git-ignored; has a README).
- **Check before using publicly:** the channels note says the official TNeGA homepage names C. Joseph Vijay as Chief Minister, and that "Ungaludan Stalin" and "Makkaludan Mudhalvar" are legacy names. Not independently verified.

## 5. Product direction (committed)
`docs/architecture/PRODUCT_READINESS_2026-11-29.md`: where build 5 stands, nine workstreams with "done when" tests, limits, openings, reusable concepts, pending items, and what other states would need.

**Workstreams:**
- W1: load the researched channels, fields and places as reviewed, versioned data.
- W2: ask only what the chosen channel needs, switching to typing, a map pin or a photo where speech is weak.
- W3: the location pipeline from the research.
- W4: a real post-call engine with honest states and follow-up.
- W5: delivery partners. This needs the owner, not code.
- W6: platform and API.
- W7: WER and cost measurement.
- W8: porting the studio.
- W9: privacy and consent.

**Limitations (owner-approved list):**
- We don't control whether a complaint gets resolved; the office does.
- No channel publishes an API we could file through, so email with the citizen's consent, and handing the citizen a pre-filled form, are the realistic routes.
- Contact data goes stale; the municipal email list dates from April 2023.
- Village names and Tamil place names are sparsely covered in the open data.
- Elderly, rural and phone-line speech is untested.
- Running cost per call needs a funder.
- Scheme names change with governments.
- Fake or mass complaints can be reduced, not stopped.

## 6. Iteration 6 (ready to hand over)
- `docs/build/bundle/PROMPT_ITERATION_6.md`, in order of return:
  - **F** civic data packs (W1);
  - **G** post-call engine (W4);
  - **H** contract-driven intake (W2);
  - **I** location pipeline (W3);
  - **J** API and platform minimum (W6);
  - **K** measurement (W7).

  It includes a **frozen API contract** for the UI session, and an ownership split: the agent owns the backend, the UI team owns `frontend/`.
- `docs/build/bundle/routing_golden_cases.jsonl`: 16 routing and intake cases (Coimbatore, Madurai, Kumbakonam, Hosur, Tambaram, Trichy P0, Salem bill, Tirunelveli ration, NHAI, village, TNPCB photo, MTC, the generic "bus stand"). New expectation keys are in the prompt. They must fail on build 5.
- `handoff/nammakural-v4-agent-context.zip`: 48 files, 306 KB. It adds prompt 6, the routing cases, the three research notes and JSONs, the readiness doc, the console benchmark and the screen-to-API map. Checked to contain no key, audio, database or trace.

## 7. Commits this session (branch `voice/grievance-e2e-flow-v1`, not pushed)
| Commit | What |
|---|---|
| `757c57e` | Console benchmark, 16 studio proposals, form controls in the mockup; API map |
| `b532d8c` | Intent-to-fields and location research, routing generator script |
| `d6a7928` | Channels-by-district research |
| `1a33029` | LOG and CONTEXT for the research |
| (final) | Readiness doc, iteration 6 prompt, routing golden cases, v4 bundle, this handoff, md updates |
