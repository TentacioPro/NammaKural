# Review: Open-Voice-Drafter build 4 (`open-voice-drafter (4).zip`)

Reviewed 29 Nov 2026 against the D1–D9 list in `open-voice-drafter-build3-review.md` and `PROMPT_ITERATION_4.md`. Compared with build 3, ignoring line endings. Tests, gates and audit ran in an isolated scratch venv (Python 3.11, Windows, no Sarvam key). Conversations were driven through `/v1/sessions/{id}/turn`. The React app was built and opened at `/citizen` at 375 px.

## Summary

**Real progress on the conversation, but the gates still grade themselves generously, and two new correctness bugs matter more than anything cosmetic.** A Madurai complaint is routed to a Chennai zone office, and a casual "seri, seri" seals a complaint.

| Check | Agent's claim | What I found |
|---|---|---|
| Tests | 47 passed, 2 skipped | **Confirmed:** 47 passed, 2 skipped (live Sarvam), on Windows with no extra installs |
| Golden gate | 35/35 + 3/3 + 34 geo, 0 wrong wards | **Runs, but grades 29 of 137 expectations.** 11 of the 35 cases pass with no assertion at all (E4) |
| Call sim | 4/4 | Confirmed, at text level only |
| Call replay | skipped, release gate false | **Confirmed and honest.** But there are no WAVs, and the generator script the manifest names isn't in the zip (E10) |
| Concept audit | 12 verified, 74/195 criteria tested | **Confirmed and honest:** criteria-level, 59 partial |
| Citizen UI | screens 01–08 aligned | `/citizen` now serves React, revision stamp starts at 0, no slip inputs, 0 overflow at 375 px, 0 console errors. Data shown on the slip is partly hardcoded (E9) |

## Iteration 4 corrections

| # | Correction | Status |
|---|---|---|
| D1 | Windows imports | **Done.** Fixed IST offset, plus `tzdata` in requirements |
| D2 | Run all golden cases honestly | **Partial.** All 35 run, and PASS/FAIL is per case, but most expectation keys are ignored (E4) |
| D3 | Resolver in the conversation | **Done for the three probes.** Velachery fills Ward 178; Anna Nagar asks in Tamil between Tower Park (103) and Anna Arch (102); Madurai captures the district and abstains on the ward. The agency is wrong, though (E1) |
| D4 | Tamil only in `tts_text` | **Partial.** The English acknowledgements are gone, but agency names are spoken in English, and the test strips exactly the leaking names before checking (E5) |
| D5 | Read back first; no yes/no in slots | **Done.** The read-back comes first, name and phone aren't asked, and "aama" no longer becomes a name. A new problem: yes-words now count as seal confirmations (E2) |
| D6 | Grouped number read-back | **Done.** "98412 34567 — சரியா?" A new problem: the digits also fill the duration (E7) |
| D7 | Simulator | **Partial.** `call_sim.py` has 4 text personas; `call_replay.py` skips honestly; no audio was generated (E10) |
| D8 | Honest coverage | **Done.** Criteria-level audit, 74/195 criteria tested |
| D9 | Citizen UI matches design | **Mostly done.** The remaining issues are under E9 |

## New defects

**E1 (critical): "bus stand" means Adyar, everywhere in Tamil Nadu.** `config/vocab_packs/v1/tamil_civic_pack.yaml` lists `"bus stand"` (and `"ward 14"`) as aliases of `GCC_ZONE_13_ADYAR`. So:

> "Madurai Periyar bus stand kitta kuppai edukkala, moonu naala"
> → `district: Madurai`, `jurisdiction: Greater Chennai Corporation - Zone 13 (Adyar)`, `target_agency: GCC Solid Waste Management - Zone 13`
> → spoken: "…Greater Chennai Corporation Solid Waste Management - Zone 13 துறைக்கு வரைவு தயார் செய்துள்ளேன். சரியா?"

That is a confidently wrong destination, which the PRODUCT thresholds forbid. The gate doesn't see it, because it checks district and ward, never jurisdiction or agency. Fixes:
- Remove generic nouns (bus stand, market, temple, school) from jurisdiction aliases.
- Make jurisdiction and agency come from the resolved district and ward, and abstain when those are absent.
- Gate on `jurisdiction` and `target_agency` too: a jurisdiction outside the resolved district counts as confidently wrong.

**E2 (seal): casual yes-words seal a dispatch.** `affirmative_phrases` (aama, seri…) count toward the double confirmation. After the read-back, "seri", "seri" moves the case to `CHANNEL_OPENED`. The "aama" that answers the read-back's "சரியா?" is counted as seal 1 of 2. Invariant I2 asks for the confirmation keyword ("உறுதி / Confirm") twice, or a popup OK plus "உறுதி" once.
- Keep the read-back answer separate from the seal.
- Count only the seal keywords ("உறுதி", "urudhi", "confirm") toward sealing.
- Add golden tests: "seri seri" must not seal, and "aama" + "உறுதி" must leave the case at 1 of 2.

**E3 (honesty): it says the complaint was queued at the department.** `gcc_pgrs.yaml` is `delivery_mode: handoff_package` with `supports_official_receipt: false`, yet the final reply says "உங்கள் புகார் வரைவு உறுதி செய்யப்பட்டு … துறைக்கு வரிசையில் சேர்க்கப்பட்டது" (your complaint has been added to the department's queue). The welcome screen says "We … submit it through an official channel on your behalf." For a handoff channel, both must say the filing is ready for the citizen to submit, and how to do it. Claiming a submission needs a receipt (AGENTS rule).

**E4 (gate): golden cases mostly unasserted.** The fixtures carry 137 expectations; `eval_gate.py` checks four keys (`urgency.helpline`, `landmark.ward`, `ambiguous_area`, `blocked_reason`), which is 29 expectations. These 11 cases pass with zero assertions:
- tamil-streetlight
- issue-missing
- place-missing
- **p1-electrical**
- p2-false-closure
- greeting-and-mic-check
- ignore-backchannel
- **barge-in-repair**
- road-waterlogging-intent-correction
- focused-waterlogging-passability
- **gcc-streetlight-correction-and-hazard**

Fix: map every expectation key to an OVD field (fsm_state names, service_id → category, urgency.tier → safety priority, and so on). Any key without a mapping must be reported as `unchecked` with a count, never silently passed.

**E5 (Tamil): English agency names in speech.** `tts_text` contains "Greater Chennai Corporation Electrical Wing / T N E B Central", "Metro Water Sewerage - Area 13" and Latin landmarks. `test_d4` removes `Greater Chennai Corporation|GCC|Back Side|…` before asserting, so it passes by construction.
- Give every agency a Tamil spoken name in the locale file.
- Speak landmarks in Tamil script, as the Anna Nagar question already does ("டவர் பார்க்").
- Make the test assert on unmodified `tts_text`.

**E6 (privacy, I4): the phone is stored in clear in the agent's reply.** In `session_turns`, the citizen's transcript is redacted (`en number [REDACTED_PHONE]`), but the stored agent text keeps "உங்கள் தொலைபேசி எண் 98412 34567". Redact stored agent text with the same rules.

**E7: phone digits fill other slots.** After "en number onbathu ettu naalu onnu rendu moonu naalu anju aaru ezhu", `duration` became "moonu naal" ("moonu" is the digit 3). A digits-only utterance must fill only the digits slot.

**E8: the case status goes backwards.** After `CHANNEL_OPENED`, an extra "உறுதி" changes the case to `APPROVED` and repeats the completion message. The outbox stays idempotent (one row per case, checked). Sealed cases should ignore further seals, and a status must never move backwards.

**E9 (UI): the slip shows data the backend didn't send.**
- `CitizenCallSurface.tsx` initialises `channel: "CM Cell 1100 / Official Email"` and never updates it from `fallback_channel`. A Ward 103 GCC case shows "CM Cell 1100".
- The mandate checkbox starts ticked (`mandateAttached: true`). Consent must be opt-in.
- The issue line shows the raw utterance, not the recognised issue ("தெருவிளக்கு எரியவில்லை").
- Internal concept codes reach citizens ("Citizen Mandate (C70)").
- The body font is still `Inter, "Noto Sans Tamil"`; D9 asked for Mukta Malar at the root.

**E10 (simulator): no audio was made.** `evals/audio/manifest.json` cites `eval/generate_synthetic_audio.py`, which isn't in the zip. There are no WAVs. Ship the generator, and generate the clips once a key is available.

## Probes (verbatim results)

| Caller says | Result |
|---|---|
| "Tower Park pakkathula streetlight eriyala, rendu naala" | Ward 103, Zone 08, read-back with "சரியா?" first ✔. The agency is spoken in English (E5) |
| then "aama", "உறுதி" | Sealed (E2), with a "queued at the department" message (E3) |
| "Anna Nagar la streetlight eriyala" | One Tamil question: Tower Park (103) or Anna Arch (102) ✔ |
| "Madurai Periyar bus stand kitta kuppai edukkala, moonu naala" | District Madurai ✔, no ward ✔, **jurisdiction GCC Zone 13 Adyar ✘** (E1) |
| "current wire தண்ணில விழுந்துருக்கு" | P0, Tamil message with 1912 / 108 / 112 ✔ |
| "இந்த பிரச்சனையை தீர்த்து வையுங்க" | No hazard ✔; asks which issue in Tamil ✔ |
| "Velachery Vijayanagar bus stand saakkadai overflow" + spoken digits | Ward 178 ✔, grouped read-back ✔, duration polluted (E7) |
| correction "illa, Anna Arch pakkam" after one "உறுதி" | Revision bumps, confirmation resets to 0 ✔ |

## Verdict

Keep build 4 as the base. Iteration 5, in order:
1. E1 and E2: wrong destination and the seal.
2. E3 and E6: honesty and privacy.
3. E4: make the gate see these bugs. Every fix gets a golden case that failed before.
4. E5, E7, E8: conversation polish.
5. E9: UI data binding.
6. E10: the audio generator.

The corrective prompt is `PROMPT_ITERATION_5.md` in the bundle.
