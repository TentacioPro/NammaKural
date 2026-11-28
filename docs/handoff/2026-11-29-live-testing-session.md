# Session handoff: Round 2 deck, build 4 review and live testing (29 Nov 2026)

This session continued from `docs/handoff/2026-11-29-v2-rebuild-session.md`, which still holds the background: goal, boundaries, design state, review procedure and decisions on record. This file records everything done in this session and where to pick up.

## 1. Resume here
1. **The owner is handing `handoff/nammakural-v3-agent-context.zip` to the coding agent** with `PROMPT_ITERATION_5.md` inside it. Build 5 will come back as `open-voice-drafter (5).zip` in Downloads.
2. **Priority while the agent works: validate the operator console (Theru studio, design screens 09–24).** The plan is in section 7. Ask the owner for their specific tweaks before starting.
3. When build 5 arrives:
   - do the desk review (procedure in the v2 handoff, section 6);
   - then **rerun the 10 live scenarios** with the harness (section 5 here) against the "90% gold" bar (section 6);
   - write `docs/audit/open-voice-drafter-build5-review.md` and the live trace, then the next prompt.
4. After build 5: turn the validated operator console into code before build 6.
5. **The Round 2 deadline is 30 Nov 2026, 23:59 IST.** The deck is drafted (section 2); the demo video and the Scaler submission are still open.

## 2. Round 2 pitch deck
- The live deck is a private Slides artifact: <https://claude.ai/artifact/EA2gjg48xV4twpCKXYmV96>. Its source copy is in `docs/round2/deck/` (README lists the 12 slides).
- It describes **this branch's** working voice loop. I re-ran the tests on 29 Nov: **pytest 125 passed** (Playwright excluded) and **golden gate 35/35**. The 28 Nov failure of `gcc-streetlight-correction-and-hazard` no longer reproduces.
- Placeholders still open:
  - yearly complaint volume (needs a published GCC or CM Helpline figure);
  - team name;
  - YouTube demo link;
  - optional live link.

  Export the PDF from Share › Export.

## 3. Build 4 desk review
- `docs/audit/open-voice-drafter-build4-review.md`. Build 4 runs on Windows: 47 passed, 2 skipped without a key. D1–D9 were mostly fixed.
- Desk findings **E1–E10**. The worst are:
  - **E1:** "bus stand" is an alias of Adyar, so a Madurai complaint goes to GCC Zone 13;
  - **E2:** yes-words seal a complaint;
  - **E3:** "queued at the department" is claimed without a receipt;
  - **E4:** the gate checks only 29 of 137 golden expectations.
- Production-readiness assessment, given to the owner:
  - every case is dispatched through one global `active_channel`, so the case's own channel is just a label;
  - the email and WhatsApp "sandbox" modes make up `SBX-…` receipts and mark cases VERIFIED;
  - the only real path is an `authorized_api` webhook, and no partner exists;
  - there's no status loop;
  - SQLite, with the outbox worker running inside the request;
  - studio routes have role and key checks only when `OVD_OPS_API_KEY` is set.

  Estimate given: 3–4 agent iterations to a supervised Chennai pilot, 4–6 more for a public Chennai launch. Statewide needs data and partnerships, not just iterations.

## 4. Live testing build 4 (real Sarvam audio, owner's voice)
**Why:** build 4's text-level gates passed while real calls failed. Live testing is now part of every review.

**What was built:** `docs/build/live_harness/`. Its README has usage and the list of harness workarounds.
- **`run_live.py`** loads `SARVAM_API_KEY` from `.env` (never printed) and installs `SarvamSaarasStreamingASR` and `SarvamBulbulStreamingTTS` directly. Build 4's Ops provider swap changes only the config for speech-to-text and TTS; only the `sarvam_e2e` preset swaps the objects, and it also swaps the planner for an LLM.
  - It keeps the build's deterministic planner.
  - It wraps ASR finalize, the Sarvam call, `process_utterance`, TTS streaming and the turn coordinator, plus HTTP and browser events, writing JSONL to `LIVE_OUT_DIR`.
  - It serves `/tester`, `/trace/{session}`, `/harness/pace` (live speed) and `/harness/client` (browser events) on port 8795.
- **`tester.html`** is a call tester in the Theru look:
  - a scenario picker with the 10 scripted calls;
  - Start/End call, Mute, Interrupt, and voice interruption in the browser (needs headphones);
  - speed sliders for read-back and normal pace;
  - the live petition slip, a trace panel, and a per-reply latency chip;
  - queued, non-overlapping playback.
- **`analyze_trace.py`, `latency.py`, `export_transcripts.py`, `smoke_ws.py`, `codec_probe.py`:** per-call readouts, the latency waterfall (server and browser-measured), transcripts, a synthetic Tamil smoke test, and the Bulbul codec probe.

**Harness workarounds (each is a build defect, listed for the agent):**

| Finding | Workaround |
|---|---|
| L1 | Bulbul stream `linear16`, because the build asks for MP3 and plays it as PCM (static) |
| L2 | Skip the discarded inner TTS, which doubled latency and cost |
| L18 | Cap the STT buffer at 28 s (Sarvam rejects anything over 30 s) |
| L12 | Harness goodbye after sealing |
| — | Pace control |

**Calls:**
- a first call with static (`studio-live-1`);
- a synthetic smoke test;
- **10 scripted owner calls (76 turns):**
  - Chennai happy path, Anna Nagar disambiguation, Madurai, Kongu (Coimbatore), Nellai (Tirunelveli), P0 live wire;
  - mid-call correction, interruption, no headphones with noise, English plus phone digits.

**Results (`docs/audit/open-voice-drafter-build4-live-trace.md`):**
- **46 live findings, L1–L46**, each with evidence and mapped to the concept it violates.
- **0 of 10 calls produced a fully correct complaint.**
- 7 were sealed, 0 were dispatched (all 8 outbox rows PENDING), and 0 were ended by the agent.
- English office names appeared in every call.
- Browser-measured end of speech → you hear it: **median 1,327 ms, p90 1,698** (n=33). On the server, STT is 638 ms median and TTS first chunk 632 ms.
- "Slower inside the flow" was the 0.75× pace on read-backs and seal prompts (40% longer to listen to), not processing.
- The agent generates about as much audio as the call lasts.
- Tools: `check_duplicate_cases` ran on every turn; there's no end_call, mute or transfer-by-voice tool.
- Coverage gaps still open:
  - more speakers (a woman, an older person, a rural accent);
  - two issues in one call, out-of-scope requests, consent withdrawal, a repeat within 24 h;
  - long silence, a network drop, two calls at once, a phone line, a photo attachment.

**Concepts:**
- The 65 concepts did anticipate these failures. Build 4 tested about 1 of 3 criteria per concept (the text-level one), and its audit counted `min(tests, criteria)`.
- C66–C79 had no criteria in our `CONCEPTS.json`, so build 4 marked them verified on 0/0.
- **Fixed:** `docs/build/CONCEPTS.json` now has 254 criteria: 3 for each of C66–C79 and 17 "Live:" criteria. `docs/build/add_live_criteria.py` records how they were added.

**Evidence (kept as proof, local only):** `evidence/live-calls/2026-11-29-build4/`.
- 89 WAVs (the exact audio sent to STT);
- `trace_call1.jsonl` and `trace.jsonl`;
- `transcripts.md`, the summaries, `latency_all_calls.txt`;
- `live.db`, the build's own audit export, and a README.

`evidence/` is **gitignored**: it holds the owner's voice and transcripts, and invariant I4 forbids committing them. It lives only on this machine (D:); back it up to private storage if it needs to survive the disk.

## 5. How to live-test the next build
This is also section 10 of the v2 handoff.
1. Extract `open-voice-drafter (N).zip` **outside the repo**, make a venv (`python -m venv`), install `requirements.txt`, then run `npm install && npm run build` in `frontend/`.
2. Run:
   ```powershell
   $env:OVD_BUILD_DIR = "<extracted build>"
   $env:LIVE_OUT_DIR = "D:\NammaKural\evidence\live-calls\<date>-build<N>"
   <venv>\Scripts\python.exe -I docs\build\live_harness\run_live.py
   ```
3. Run `smoke_ws.py`: the transcript should come back, and the reply audio's zero-crossing rate should be under 0.3.
4. The owner calls through `http://127.0.0.1:8795/tester` in Chrome with headphones, one scenario per call (Next call → picks a fresh session id).
5. Run `analyze_trace.py`, `latency.py` and `export_transcripts.py <dir>`, then query `live.db` for cases, outbox, audit and 10-digit numbers.
6. Write the build's live-trace doc, map findings to concepts, and add "Live:" criteria where none covers a finding.
7. For build 5, first check which harness workarounds are still needed: each one still needed is an unfixed defect.

## 6. Iteration 5 (with the agent now)
- `docs/build/bundle/PROMPT_ITERATION_5.md` covers E1–E10 + L1–L46 in milestones A (audio) → B (routing) → C (dialogue) → D (post-call) → E (citizen mic). The rules:
  - write a failing case first, from live evidence;
  - map each test to its acceptance criterion;
  - never strip text or edit a check's input to make it pass;
  - run in the harness with no workarounds.
- `docs/build/bundle/live_golden_cases.jsonl`: **20 synthetic multi-turn cases** written from the live failures, with a strict expectation schema. Unknown keys fail. They must fail on build 4 and pass on build 5. They're synthetic lines, not the owner's recordings.
- **The "90% gold" acceptance:**
  - all golden cases pass, with `unchecked: 0`;
  - a real-audio replay of the 10 scenarios;
  - server median ≤ 1,000 ms;
  - no harness workarounds;
  - then the owner's live rerun: **≥ 9 of 10 fully correct complaints** (right issue, the caller's own place words, right office, issue text = the complaint, Tamil-only speech, ends with a goodbye, honestly dispatched or handed off).
- The bundle is **`handoff/nammakural-v3-agent-context.zip`** (renamed from v2; the folder inside the zip is also v3): 38 files, 198 KB. It contains the live trace, the golden cases, the harness, the 254-criterion concepts and both prompts. It was checked to contain no API key, audio, database or traces.

## 7. Next priority: validate the operator console (while the agent builds)
The design is `frontend/mockups/nammakural-revamp.html`, screens 09–24 (studio). Citizen screens 01–08 are approved. Background and the screen list are in section 5 of the v2 handoff. **Ask the owner for their tweaks first.** Then run these passes:
1. Motion: `web-motion-auditor` + `motion-director`: interruption, reduced motion, hover only on fine pointers.
2. `frontend-design-deslop` self-audit and the bare-structure check, then write the operator section of `DESIGN.md`.
3. Keyboard and screen reader: live-call rows focusable; flow-graph node roles; arrow keys on the pipeline rail.
4. Narrow panes: rail labels truncate below about 1,000 px (two rows, or vertical).
5. Content realism: numbers consistent across screens.

**New inputs from live testing, to build into the studio:**
- The **Live calls / Playground** screens should show what the harness proved useful:
  - a per-turn waterfall (end of turn → STT → orchestrator → TTS first chunk → browser playback);
  - STT seconds sent vs speech;
  - the seal state and draft revision;
  - English-in-speech flags;
  - voice interruptions, mute and playback cut-offs.
- **Call review and feedback** should do this per finding:
  - play the turn's WAV;
  - show the transcript next to the agent's text;
  - "promote to golden case", writing in the `live_golden_cases.jsonl` schema (C77).
- **Quality and cost** should show STT audio sent vs speech share (L3), TTS characters per call, and agent talk time vs call time (L30).
- **Ops and providers** must swap real adapter objects, not only the config (the build 4 bug), and show the pace controls the owner used (0.95 read-back / 1.1 normal; they tried 1.4).

Gate before calling it validated: `impeccable detect --json` returns `[]`; Playwright finds 0 console errors and 0 overflow at 1440, 768 and 390 px on all 25 screens. Then flip the bundle labels (`docs/build/bundle/DESIGN.md` and `PROMPT.md` currently say screens 09–24 are a proposal awaiting approval) and rebuild the zip.

## 8. Commits this session (branch `voice/grievance-e2e-flow-v1`, pushed)
| Commit | What |
|---|---|
| `96843df` | Build 4 desk review, first iteration 5 prompt, bundle |
| `3433de0` | Live harness, live trace (calls 1–6), CONCEPTS.json criteria |
| `fdd3d4a` | Evidence kept in the project and gitignored; transcript exporter |
| `fe78b34` | Calls 7–10 traced; outcome over all 10 calls; latency.py fix |
| `586f487` | Full iteration 5 prompt, 20 live golden cases, bundle with harness and trace |
| `a410115` | Bundle renamed to v3 |
| (final) | This handoff, the deck source, codec probe, criteria script, md updates |

`ovd/v2-base` is unchanged (pushed, not merged). Builds 2–4 are still not imported there (optional).

## 9. Environment notes
- Build 4 zip: `C:\Users\Abishek\Downloads\open-voice-drafter (4).zip`. The scratch extract and venv were deleted at the end of the session; re-extract with section 5 if needed.
- `SARVAM_API_KEY` is in `D:\NammaKural\.env` (gitignored). The harness and smoke scripts read it via `NK_ENV_FILE` (default `D:/NammaKural/.env`).
- Python 3.11 (`python`) for OVD builds; the repo `.venv` is 3.13 (pytest for this branch: `.venv/Scripts/python.exe -m pytest -q --ignore=tests/test_a11y_playwright.py tests`; golden: `analytics/eval_gate.py --golden analytics/golden_cases.jsonl`).
- Sarvam facts verified live:
  - the Bulbul stream supports `mp3, linear16, mulaw, alaw, opus, flac, aac, wav` (`linear16` = raw PCM);
  - Saaras sync STT rejects audio over 30 s;
  - Saaras returns spoken Tamil digits as numerals;
  - it sometimes returns Gujarati or Devanagari script on short Tamil words.
