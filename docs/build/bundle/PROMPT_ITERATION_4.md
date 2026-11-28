# Iteration 4 prompt (paste into the agent working in the build-3 repository)

---

Continue as the engineering team for NammaKural. Your last build (build 3) runs, and its gates are honest about what they skip. An independent review is in `reference/audits/open-voice-drafter-build3-review.md`; read it first. Everything in `AGENTS.md` (I1–I7, H1–H6) and `PRODUCT.md` still applies.

Fix the defects in this order. For each one, first write a failing test that reproduces the reviewer's exact finding, then fix it, then keep the test.

## Gates first
1. **D1, Windows imports.** `ZoneInfo("Asia/Kolkata")` crashes on Windows without `tzdata`. Use a fixed IST offset (`timezone(timedelta(hours=5, minutes=30))`) or add `tzdata` to `requirements.txt`. Run `make test` on Windows and Linux.
2. **D2, golden cases.** `eval_gate.py` must run all 35 cases in `eval/fixtures/nammakural_golden_cases.jsonl` plus the existing 3, and record each case as PASS or FAIL from its own assertions. A gate that marks failing cases "PASS" is an H2 violation.

## Conversation
3. **D3, the resolver in the real path.** Location resolution must happen inside `process_utterance`. Add conversation-level tests (through `/v1/sessions/{id}/turn`) for:
   - "Velachery Vijayanagar bus stand saakkadai overflow" → Ward 178 in the slots, no repeated "where?".
   - "Anna Nagar la streetlight eriyala" → one Tamil question offering the Ward 102 and Ward 103 landmarks; no ward is guessed.
   - "Madurai Periyar bus stand kitta kuppai edukkala, moonu naala" → district Madurai captured, ward abstained, issue and duration captured, fallback channel chosen.
   Replace the gate's 7 direct resolver calls with these conversation tests, plus at least 30 more from `data/geo`.
4. **D4, Tamil only.** In the Tamil locale, no spoken `tts_text` may contain a Latin-script sentence. Move every acknowledgement ("Thanks—I've noted…", "Got it…") into the locale file in Tamil. Strengthen `test_05` to assert this for every reply in the golden suite.
5. **D5, read back first; ask for identity only when needed.**
   - After issue and place are known, the next turn is a slow Tamil read-back plus "சரியா?". Name and phone come after the read-back, and only when the channel genuinely requires them.
   - Requiredness copied from `data/civic/tn_public_catalog.json` stays `null` when the source says unknown. Treat `null` as "do not ask by voice; the citizen enters it in the handoff".
   - Yes/no words (aama, seri, ஆமா, சரி, உறுதி, illa) must never fill a free-text or digits slot.
6. **D6, number read-back.** Never echo the raw utterance. Read digits back grouped (98415 01234) at the critical read-back rate, in Tamil.

## Citizen UI
7. **D9, match `design/nammakural-revamp.html` screens 01–08.**
   - Serve the React app at `/citizen`; delete the inline stub in `backend/api/app.py`.
   - On the call screen: no nav and no editable slip inputs. The slip fills from speech, each line has an "Edit" action, and the stamp starts at revision 0.
   - Show the latest caption. Dock labels must not wrap at 390 px. Root font: Mukta Malar.
   - Gate: `impeccable detect --json` returns `[]`, and Playwright finds 0 console errors and 0 horizontal overflow at 1440, 768 and 390 px on all 8 screens.

## Simulator and audit
8. **D7, simulator (C76).**
   - Generate cached synthetic caller audio once with Bulbul from scripted Tamil and Tanglish lines (synthetic text only) into `evals/audio/`, with a manifest.
   - `make call-replay` streams those WAVs through `/ws/voice` with real Sarvam ASR and TTS and scores against PRODUCT.md thresholds.
   - Without a key, it reports `skipped` and the release gate is **not** passed.
9. **D8, honest coverage.** Map each acceptance criterion in `concepts/CONCEPTS.json` to at least one test. A concept is `verified` only when every criterion has a passing test. Report criteria coverage (for example "C66: 2/5 criteria tested"). Stop letting one broad test verify several concepts.

## Out of scope this iteration
The operator studio UI. `design/nammakural-revamp.html` screens 09–24 are still a proposal under owner review; do not implement them.

## Finish
Update LOG.md and write `MILESTONE_M0_PRIME_DEMO.md`: how a non-engineer runs the citizen app, makes a Tanglish streetlight call, and what they should see and hear. Report test, gate and audit numbers with their output.

---
