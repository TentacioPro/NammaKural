# Iteration 5 prompt (paste into the agent working in the build-4 repository)

---

Continue as the engineering team for NammaKural. Build 4 fixed most of D1–D9; the independent review is in `reference/audits/open-voice-drafter-build4-review.md`. Read it first. `AGENTS.md` (I1–I7, H1–H6) and `PRODUCT.md` still apply.

For every item: first add a failing golden case or test that reproduces the reviewer's exact finding, through `/v1/sessions/{id}/turn`. Then fix the code and keep the test. Never edit a test's input or strip text from a reply to make it pass.

## 1. Wrong destination and the seal (blockers)
1. **E1, routing outside Chennai.** "Madurai Periyar bus stand kitta kuppai edukkala, moonu naala" currently gets `jurisdiction: Greater Chennai Corporation - Zone 13 (Adyar)`.
   - Remove generic nouns (bus stand, market, temple, school, hospital) and stray ward numbers from `entity_aliases.jurisdictions` in `config/vocab_packs/v1/tamil_civic_pack.yaml`.
   - Derive `jurisdiction` and `target_agency` only from the resolved district and ward. With a district but no ward, use the district-level body from `data/geo/tn_38_districts.json`, or leave them empty and use the fallback channel.
   - The gate counts any jurisdiction or agency outside the resolved district as **confidently wrong**.
2. **E2, sealing.** The read-back question ("…சரியா?") and the seal are separate steps.
   - Yes-words (aama, seri, ஆமா, சரி) answer the read-back only.
   - Only the seal keywords ("உறுதி", "urudhi", "confirm") count toward the two confirmations (I2). The other path is a popup OK plus one spoken "உறுதி".
   - Required tests: "seri", "seri" does not seal; "aama", "உறுதி" leaves the case at 1 of 2; "aama", "உறுதி", "உறுதி" seals.

## 2. Honesty and privacy
3. **E3.** For `delivery_mode: handoff_package` channels (GCC PGRS today), the final Tamil reply must say the filing is ready for the citizen to submit and how (portal link or 1913), never that it was queued at the department. Change the welcome copy too: no "submit on your behalf" unless the channel accepts a representative's submission with a mandate.
4. **E6.** Apply the PII redactor to stored agent text (`session_turns`) as well as the transcript. Add a test that no 10-digit number survives in any stored column.

## 3. Make the gate see these bugs
5. **E4.** `eval_gate.py` must check every expectation key in `eval/fixtures/nammakural_golden_cases.jsonl` (137 today), each through a documented mapping to an OVD field.
   - Keys with no mapping are reported as `unchecked`, with their count, and the gate prints the count.
   - A case with any unchecked key can't be reported as PASS; report it as `PARTIAL`.
   - Add the E1, E2, E7 and E8 cases to the golden set.

## 4. Conversation polish
6. **E5.** Give every agency in the vocab pack and channel configs a Tamil spoken name, and speak landmarks in Tamil script ("டவர் பார்க்"). `test_d4` must assert on the **unmodified** `tts_text`; delete the regex that strips names before checking.
7. **E7.** A digits-only utterance fills only the digits slot; "moonu" inside a phone number must not set `duration`.
8. **E8.** Once a case is sealed, further seal words change nothing, and a case status never moves backwards. Reply with the status instead.

## 5. Citizen UI
9. **E9.** In `frontend/src/workspaces/CitizenCallSurface.tsx`:
   - Bind the slip's channel to the backend's `fallback_channel` or `channel`, with no hardcoded default.
   - The mandate checkbox starts unticked.
   - The issue line shows the recognised issue in Tamil, not the raw utterance.
   - No concept codes (C70 and the like) in citizen copy.
   - Set the root font to Mukta Malar.
   - Gate: `impeccable detect --json` returns `[]`, plus Playwright with 0 console errors and 0 overflow at 1440, 768 and 390 px.

## 6. Simulator
10. **E10.** Ship `eval/generate_synthetic_audio.py` (the manifest already names it). It must refuse to run without `SARVAM_API_KEY` and write only synthetic lines. Don't commit audio generated with a real person's voice.

## Out of scope
The operator studio (design screens 09–24) is still under owner review. Don't implement it.

## Finish
Update LOG.md. Report the test count, the gate output (including the `unchecked` count), the audit numbers and the call-sim results, with the raw output. List anything you couldn't verify.

---
