# Session handoff: v2 rebuild, audits and redesign (28–29 Nov 2026)

This file holds everything needed to continue in a new session without the old conversation. The short versions live in `CONTEXT.md ## Now`, `TODO.md` and `LOG.md`; this is the detail.

## 1. Resume here
> **Latest (29 Nov, end of day):** resume from `docs/handoff/2026-11-29-live-testing-session.md`. It supersedes the "Resume here" steps below. The agent is building build 5 from `handoff/nammakural-v3-agent-context.zip`; the operator console validation is the priority meanwhile.

> **Update (29 Nov, later session):** build 4 has been reviewed (`docs/audit/open-voice-drafter-build4-review.md`, defects E1–E10), and `PROMPT_ITERATION_5.md` is in the rebuilt bundle. Next, review build 5 against E1–E10 using section 6. The Round 2 deck is drafted as a Slides artifact (link in `CONTEXT.md`).
>
> **Update (29 Nov, live testing):** Build 4 was run with real Sarvam audio through `docs/build/live_harness/` (`run_live.py` + `/tester`). The owner made 10 calls (76 turns; 0 of 10 fully correct); the 46 live findings (L1–L46), the latency waterfall, test coverage gaps and the finding-to-concept map are in `docs/audit/open-voice-drafter-build4-live-trace.md`. `docs/build/CONCEPTS.json` gained criteria for C66–C79 and 17 "Live:" criteria. **Resume:** rewrite `PROMPT_ITERATION_5.md` to cover E1–E10 + L1–L46 with the 90% gold live acceptance in the trace doc, add the live trace to `make_agent_bundle.py`, and rebuild the zip. After build 5: revamp the operator console before build 6.

1. Read `CONTEXT.md ## Now`, then this file's sections 3 (state), 7 (open work) and 6 (how reviews are done).
2. **Waiting on:** the coding agent's **build 4** zip. It was given the rebuilt bundle `handoff/nammakural-v2-agent-context.zip` and `PROMPT_ITERATION_4.md`. When the owner hands over `open-voice-drafter (4).zip`, review it with the procedure in section 6, against the D1–D9 list in `docs/audit/open-voice-drafter-build3-review.md`.
3. **Also pending:** validation passes and tweaks on the operator studio design (section 5) before it is approved and converted to code.
4. **Deadline:** Round 2 submission closes **30 Nov 2026, 23:59 IST** (a video of 3 minutes or less, a PDF deck, the GitHub repo, and an optional live link). The demo, deck and submission are still open in `TODO.md`.

## 2. Goal and boundaries (the owner's words, distilled)
- **Goal:** automate civic grievance submission through a Tamil/Tanglish voice agent, statewide across all 38 districts. The agent collects everything in one call; we process and submit after the call, so citizens never navigate old government sites.
- **Owner's role:** wants the engineering finished by AI so they can work as a user giving feedback. Hence the "feedback studio" concept: a flagged turn becomes a permanent test.
- **I1 boundary (non-negotiable):** never automate portal logins or CAPTCHAs, and never relay a citizen's OTP. Automation goes through:
  - channels that accept a representative's submission (official email, WhatsApp queues, CPGRAMS, helplines), with a **citizen mandate** (C70);
  - assisted handoff, where we pre-fill everything and the citizen completes only the OTP;
  - a future TN government partner API, which is the real scale path.

## 3. Repository and branch state (as of 29 Nov)
| Branch | Tip | Notes |
|---|---|---|
| `main` | `0a6ccbb` | Round 2 prototype base |
| `voice/streaming-latency-v1` | `cffa1f3` | voice_v1 scaffold, specs 009–011 |
| `voice/grievance-e2e-flow-v1` | `cca7c1d` | **checked out**; specs 012–013, gap map. Holds this session's untracked files (below) |
| `ovd/v2-base` | `1a2bcf1` | **pushed to origin, not merged.** Commits: `52d6f92` build 1 imported unmodified, `5705d44` dependencies pinned (`requirements.lock.txt` for Py 3.11, `frontend/package-lock.json`, `scripts/setup.ps1`, `.gitignore`, Dockerfile using the locks), `1a2bcf1` first context bundle |
| `feat/v4-specs-*` | — | already merged into main |

**Committed on `voice/grievance-e2e-flow-v1` (29 Nov):**
- `docs/audit/`: `voice-gap-assessment.html`, `kimi-agent-stack-eval.md`, `open-voice-drafter-eval.md`, `open-voice-drafter-build2-review.md`, `open-voice-drafter-build3-review.md`
- `docs/build/`:
  - `AGENT_BUILD_PROMPT.md` (generic kit, C66–C79)
  - `OVD_BUILD_PROMPT.md` (OVD-specific kit)
  - `CONCEPTS.json` (79 concepts with acceptance criteria)
  - `assemble_context.py`
  - `make_agent_bundle.py` (builds the zip)
  - `bundle/` (AGENTS, PRODUCT, DESIGN, PROMPT, PROMPT_ITERATION_4, README_FIRST)
- `frontend/mockups/nammakural-revamp.html`: the 25-screen design preview
- `handoff/nammakural-v3-agent-context.zip`: 38 files, about 198 KB (renamed from the v2 zip on 29 Nov for iteration 5; tracked; regenerate with `make_agent_bundle.py`)
- `docs/handoff/` (this file)

**Iteration import workflow (agreed earlier):** check out `ovd/v2-base`, unzip each new agent build over it, and commit, so diffs show exactly what changed. Builds 2 and 3 have **not** been imported yet. The zips are in `C:\Users\Abishek\Downloads\open-voice-drafter (2).zip` and `(3).zip`.

## 4. What happened this session (stages)
1. **Repo survey.** Summarised the three branches, the tech stack and function-level APIs. The test baseline on `voice/grievance-e2e-flow-v1`: pytest 125 passed (Playwright excluded); golden gate 34/35, with `gcc-streetlight-correction-and-hazard` turn 1 failing, probably due to local cooldown state (not investigated).
2. **65-concept gap audit** (from the owner's tree-map HTML in Downloads). Output: `docs/audit/voice-gap-assessment.html`.
   - Counts: 3 done, 33 partial, 23 scaffold, 6 gap.
   - Insight: two stacks exist. The live HTTP path works; the `voice_v1` scaffold is tested with fakes and not wired in.
   - It also contains the first UI revamp proposal (citizen surface versus operator surface).
3. **Kimi "Open-source Agent Stack" build.** Verdict: a pattern library, don't adopt. `session.py` can't be imported, the LLM never receives the utterance, the ASR keeps only the last second, and "தீ" substring-matches into a false fire alarm. Harvest list in `docs/audit/kimi-agent-stack-eval.md`.
4. **Build kit.** `docs/build/AGENT_BUILD_PROMPT.md`: why one-shotting fails, a constitution prompt, milestones M0–M6, and concepts C66–C79 that the tree map lacked (post-call pipeline, statewide resolver, taxonomy, channel adapters, mandate, back office, status loop, clustering, telephony, dialects, simulator, feedback studio, abuse/cost, retention).
5. **Open-Voice-Drafter build 1.** The right skeleton with fake organs: hint-text ASR, sine-tone TTS, a hardcoded concept audit, English-only in practice, missed Tamil hazards. Recommended as the base, with NammaKural's working parts transplanted in. Outputs: `docs/audit/open-voice-drafter-eval.md` and `docs/build/OVD_BUILD_PROMPT.md` (rules H1–H5, M0′, M1′).
6. **Build 1 imported** as `ovd/v2-base` with pinned dependencies and pushed. The UI then was a dark developer studio.
7. **Skills installed** to `~/.claude/skills` after a safety review of each repo:
   - **Remocn** (`f6aee74`): `remocn`, `remocn-video`, `remocn-add`, `remocn-setup`, `remocn-changelog`. The last four were renamed from generic names.
   - **cc-skills** (`50a3383`): only `frontend-design-deslop`.
   - **Awesome Motion Design** (`43da953`): `motion-director`, `web-motion-auditor`, `site-motion-excellence-director`, `remotion-video-agent`, `generative-media-director`.
8. **Revamp mockup.** `frontend/mockups/nammakural-revamp.html`, theme "Theru". The owner said the citizen app is "way great and right fit"; it is **approved**. The first operator screens were judged "way worse".
9. **Build 2** (agent had prompts only, no context). It didn't run (missing `data/`), the voice test passed on a placeholder transcript, and the eval gate still used `hint_text`. Review: `open-voice-drafter-build2-review.md`. Then the context bundle zip was created (`make_agent_bundle.py`) and given to the agent.
10. **Operator studio redesign.** 16 screens with real controls (section 5). The owner said it "looks way better" but needs **more validation passes and tweaks before converting to code**.
11. **Build 3** (with the bundle). It runs: 39 tests pass, 2 are skipped honestly without a key. 5 of 7 corrections are done. Nine defects (D1–D9) are in `open-voice-drafter-build3-review.md`. I wrote `PROMPT_ITERATION_4.md` and rebuilt the bundle; the owner gave it to the agent.

## 5. Design state (`frontend/mockups/nammakural-revamp.html`)
Open it via a local server or directly from disk. A screen picker is on the left.

**Theme "Theru":**
- **Fonts:** Anek Tamil (display), Mukta Malar (body), IBM Plex Mono (numbers).
- **Colour (OKLCH):** neem accent `oklch(.45 .1 168)`, turmeric used only for stamps, danger only for P0, amber for "thinking" and SLA risk. No indigo.
- **Shape:** 6 px controls, 12 px panels, edges not shadows.
- **Motion:** 120, 200 and 320 ms; transform and opacity only; reduced-motion swaps movement for a fade.
- **Signature:** the petition slip that fills in as the citizen speaks, with a revision stamp.
- **Text on tints:** `*-soft-fg` tokens.

**Screens:**
- **00:** design system.
- **01–08, citizen (APPROVED):** welcome and consent, live call (with a "Play this call" script), clarify place, safety interrupt, read-back and confirm ×2, after-call status timeline, my requests, sign-in and typing.
- **09–24, operator studio (PROPOSAL, not approved):**
  - Live calls (listen, whisper, take over or hand back)
  - Case queue
  - Case detail
  - **Pipeline:** the signature latency-budget rail. 13 real-time stages plus 7 after-call stages; segment width is the stage's share of the 1,200 ms budget; click a stage for its settings and a "Try this stage" panel.
  - Conversation flow (clickable slot graph with a next-question preview)
  - Prompts and voice
  - Knowledge (review queue for mined terms)
  - Safety and privacy (live hazard and PII tester with Tamil word boundaries)
  - Tools
  - Playground and debugger (turn trace, state, event log, injected events)
  - Simulator and evals
  - Call review and feedback (rubric, promote a flag to a test)
  - Quality and cost
  - Coverage
  - Releases (draft-versus-production diff, canary, rollback)
  - Ops and providers
- Every control writes to a draft-versus-production config store, with an unsaved counter in the top bar and a real diff on Releases. Every endpoint in OVD's studio API (`routes_studio.py`) is mapped to a control.

**Verified:** `impeccable detect --json` returns `[]`; 0 horizontal overflow at 1440, 768 and 390 px on all 25 screens; 0 console errors; interactions exercised in a browser.

**Planned studio validation passes (not started):**
1. `web-motion-auditor` and `motion-director` review: interruption, reduced motion, hover gated to fine pointers.
2. `frontend-design-deslop` full self-audit and the "bare structure" check, then write the operator section of DESIGN.md.
3. Keyboard and screen reader: live-call table rows aren't focusable; the flow-graph SVG nodes are focusable but need roles checked; the rail needs arrow-key navigation.
4. Narrow-pane layout: rail labels truncate below about 1000 px (consider two rows or a vertical list on narrow widths).
5. Content realism: dummy numbers are consistent across screens (r43 vs r41, 1,169 ms budget).

Ask the owner for their specific tweaks before starting.

**Detector:** `~/.claude/skills/impeccable/scripts/impeccable detect --json <file>`. I6 requires `[]`.

## 6. How builds are reviewed (repeat for build 4)
1. Extract the zip to the session scratchpad, never into the repo. For comparison, extract the previous build from Downloads, or `git archive` the matching commit on `ovd/v2-base`.
2. Diff with `diff -rq --strip-trailing-cr` (zips come with CRLF), then count lines per file.
3. Make a fresh venv with `python -m venv` (Python 3.11 is the default `python`), install the build's `requirements.txt`, and run `pytest -q -rs tests`. On Windows, build 3 needed `tzdata` (defect D1); check whether build 4 still does.
4. Run `eval/eval_gate.py` and `eval/audit_65_concepts.py`. Check the gate for `hint_text` or placeholder transcripts, and check whether all 35 golden cases run (D2).
5. **Conversation probes** through FastAPI `TestClient` (`/v1/sessions/{id}/consent`, then `/turn`). Standard utterances:
   - "Tower Park pakkathula streetlight eriyala, rendu naala", then "aama", "உறுதி", "உறுதி" (expect a read-back before identity; "aama" must not become a name)
   - "Anna Nagar la streetlight eriyala" (expect Ward 102/103 disambiguation)
   - "Madurai Periyar bus stand kitta kuppai edukkala, moonu naala" (district captured, ward abstained)
   - "current wire தண்ணில விழுந்துருக்கு" (P0: 1912 + 108/112)
   - "இந்த பிரச்சனையை தீர்த்து வையுங்க" (no hazard)
   - "Velachery Vijayanagar bus stand saakkadai overflow", then the spoken digits "en number onbathu ettu naalu onnu rendu moonu naalu anju aaru ezhu" (expect Ward 178, a grouped Tamil read-back, no English)
6. **UI:** `npm install && npm run build` in `frontend/`, then run uvicorn on a spare port and open `/citizen` (and `/?surface=citizen`) at 390 px. Compare with mockup screens 01–08. Check fonts, the slip (no input boxes), the nav and the stamp.
7. Write `docs/audit/open-voice-drafter-build4-review.md`, add it to `docs/build/make_agent_bundle.py`, write the next `PROMPT_ITERATION_N.md`, and run `python docs/build/make_agent_bundle.py`.
8. Clean up the scratch extracts and venvs. The owner asked to keep C: tidy.

## 7. Open work (priority order)
1. **Review build 4** when it arrives (section 6).
2. **Round 2 deliverables, due 30 Nov 23:59 IST:**
   - a demo video of 3 minutes or less (the `remocn-video` skill is installed for this);
   - the 4-section PDF deck;
   - the final submission on the Scaler portal.
   Decide which build to demo: the NammaKural branch has a real working Tamil voice loop today, while v2 hasn't been verified with live audio.
3. **Studio validation passes** and owner tweaks (section 5), then approve and flip the bundle label (`docs/build/bundle/DESIGN.md` and `PROMPT.md` currently say screens 09–24 are a proposal awaiting approval), then rebuild the zip.
4. **Import builds 2, 3 and 4 into `ovd/v2-base`** as commits, if the owner wants the iteration history.
5. **Done:** this session's docs, mockup and bundle zip are committed and pushed on `voice/grievance-e2e-flow-v1`.
6. **Earlier carry-overs:** a live Tamil mic walkthrough; a Docker fresh-clone smoke test; the golden case failing on `voice/grievance-e2e-flow-v1`.

## 8. Decisions on record
- v2 base = Open-Voice-Drafter (deterministic orchestrator, YAML config, outbox), with NammaKural's working Sarvam and Tamil code ported from `reference/` and never imported.
- Honesty rules H1–H6 (in `docs/build/bundle/AGENTS.md`):
  - H1: no gate passes on text the test supplies.
  - H2: concept status only from passing tests.
  - H3: Tamil first.
  - H4: issue and place first.
  - H5: UTF-8 everywhere.
  - H6: ship every data file you depend on; missing data makes a feature abstain, never crash.
- Locked thresholds in `docs/build/bundle/PRODUCT.md`:
  - P0 recall 100%; hazard false positives ≤ 1%;
  - confidently wrong ward ≤ 2.0%; abstention ≤ 15%;
  - speech end to first audio: median ≤ 1,200 ms and P95 ≤ 2,000 ms (browser), with a separate telephony budget;
  - sealed drafts ≥ 90%.
- Replay suite (cached synthetic Tamil audio) gates every PR; live LLM personas run nightly. edge-tts is dev-only and never in CI.
- Citizen app approved as designed. The operator studio isn't approved until the validation passes are done.
- The agent receives context through the bundle zip, not by browsing this repo.

## 9. Environment notes
- **Platform:** Windows 11; the Bash tool is Git Bash and PowerShell is available. The default `python` is 3.11.9; the repo `.venv` is Python 3.13.5 (no `audioop`). Node 22.15, npm 10.9, git 2.49.
- **Mockup preview:** a local server on `127.0.0.1:8790` served the mockup during the session; it ends with the session. Restart it with `python -m http.server 8790 --bind 127.0.0.1` from `frontend/mockups`.
- **Sources:** the owner's tree-map HTML is `C:\Users\Abishek\Downloads\nammakural_voice_engineering_tree_map_codebase_gap_auditor.html` (65 concepts as `DEFAULT_CONCEPTS`). The Kimi zip is `D:\GAMEZZZ\Kimi_Agent_Open-source Agent Stack.zip`.
- **Privacy:** no secrets in any bundle. The only 10-digit numbers are official department helplines from the TN catalog.

## 10. Live testing a build (added 29 Nov)
1. Extract the build zip outside the repo; make a venv; install `requirements.txt`; run `npm install && npm run build` in `frontend/`.
2. Set `OVD_BUILD_DIR` (the extracted build) and `LIVE_OUT_DIR` (private scratch), then run `python -I docs/build/live_harness/run_live.py`. It loads `SARVAM_API_KEY` from `.env` without printing it.
3. Run `smoke_ws.py` to check the loop with synthetic Tamil audio; the reply audio should measure as speech, not static.
4. The owner calls through `http://127.0.0.1:8795/tester` (Chrome, headphones), following the scenario list in the tester.
5. Run `analyze_trace.py` (per call) and `latency.py` (waterfall), then query `LIVE_OUT_DIR/live.db` for cases, outbox, audit and PII.
6. Add the findings to the build's live-trace doc, map each to a concept, and add a "Live:" criterion where none covers it.
7. Keep `LIVE_OUT_DIR` as evidence under `evidence/live-calls/<date>-<build>/` (gitignored; the owner wants it kept as proof). Run `export_transcripts.py` on it. Delete only the extracted build and venv.
