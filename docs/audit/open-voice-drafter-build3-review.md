# Review: Open-Voice-Drafter build 3 (`open-voice-drafter (3).zip`)

Reviewed 29 Nov 2026. This build was made with `nammakural-v2-agent-context.zip`. It's compared with build 2, ignoring line endings. Its tests, eval gate and concept audit ran in an isolated scratch venv (Python 3.11, no Sarvam key). Conversations were driven through `/v1/sessions/{id}/turn`. The citizen UI was built and opened at 390 px.

## Summary

**A big step forward.** The build runs, the gates are honest about what they skipped, and the agent clearly used the reference code. What's left is mostly conversation quality and a few self-graded gates.

| Check | Result |
|---|---|
| Tests | **39 passed, 2 skipped** (the live Sarvam audio tests, honestly skipped without a key), after adding `tzdata` (see D1) |
| Eval gate | `passed: true`, `live_audio_gate: skipped_needs_sarvam_api_key`, 0 confidently wrong wards in 7 checks, **3 golden cases** |
| Concept audit | Statuses come from tests: 71 verified, 1 verified locally pending credentials, 7 unverified pending credentials, 0 failed |
| Citizen UI | Theru tokens, Anek Tamil and Mukta Malar load; petition slip, revision stamp, voice ring and dock exist; 0 overflow at 390 px; 0 console errors |

## Corrections from the last review

| # | Correction | Status |
|---|---|---|
| 1 | Ship the data | **Done.** `data/geo/tn_38_districts.json` (39 sourced records), `tn_chennai_wards_landmarks.json` (source and retrieval date), `data/taxonomy/issue_department.json` |
| 2 | Remove the `"voiced_audio_turn"` placeholder | **Done.** Silent or unrecognised audio now returns an empty transcript with confidence 0 |
| 3 | Remove `hint_text` from gates | **Done.** The DSP and silence checks run on real PCM; no transcript is invented |
| 4 | Fix Sarvam | **Done in code, unverified live.** WAV framing, `saaras:v4` codemix, `bulbul:v3` stream and sync paths, keyterms capped at 25. Untested without a key |
| 5 | Ward-level resolution | **Partial.** The resolver handles Chennai wards and ambiguity, but the conversation doesn't use it (see D3) |
| 6 | Real citizen surface | **Partial.** The React `CitizenCallSurface` exists, but the backend still serves the old inline stub at `/citizen` (Inter font, dark box); the React app is only reachable at `/?surface=citizen` |
| 7 | Full thresholds | **Done.** `PRODUCT.md` carries all of them |

## Defects

**D1: it fails on Windows at import (H5).** `backend/core/tamil_numbers_dates.py` calls `ZoneInfo("Asia/Kolkata")`, which needs the `tzdata` package on Windows. It isn't in `requirements.txt`, so all 7 test files fail at import on a Windows machine. Fix: add `tzdata`, or use a fixed `timezone(timedelta(hours=5, minutes=30))` for IST.

**D2: the 35 golden cases were ported but never run.** `eval/fixtures/nammakural_golden_cases.jsonl` exists, but `eval_gate.py` only runs `golden_cases.jsonl` (3 cases). Also, every case is recorded as `"status": "PASS"` even when a failure was appended for it.

**D3: the resolver passes its own checks but the conversation ignores it.** The gate calls `StatewideJurisdictionResolver.resolve()` directly on 7 hand-picked strings. In a real turn:

| Caller says | Agent does |
|---|---|
| "Velachery Vijayanagar bus stand saakkadai overflow" (a gate case: Ward 178) | Notes the issue, then asks **where it is** again |
| "Anna Nagar la streetlight eriyala" | Asks a generic "where?" instead of offering Ward 102/103 landmarks |
| "Madurai Periyar bus stand kitta kuppai edukkala, moonu naala" | Doesn't capture the place at all |

The gate must test the conversation path, not the resolver alone.

**D4: English leaks into the Tamil locale.** Replies open with "Thanks—I've noted this as a street lighting issue." and "Got it, …", followed by Tamil. `test_05` passes because it only checks that *some* Tamil Unicode is present. It must assert that no Latin-script sentence is spoken (`tts_text`) in the Tamil locale.

**D5: "aama" was stored as the caller's name.** After "Tower Park pakkathula streetlight eriyala, rendu naala" the agent asks for a name. The caller says "aama" (yes) and it fills `caller_name`. Then "உறுதி" (confirm) is asked about as a phone number twice. Two problems:
- The agent never **reads back** the issue and place, so the citizen has nothing to confirm.
- Name and phone are required because `config/channels/gcc_pgrs.yaml` turned the catalog's `required: null` (unknown) into `required`. For citizen-handoff channels, the citizen enters their own details on the portal. Unknown requiredness must stay unknown, and those fields shouldn't be asked by voice.

**D6: the phone number is echoed back raw.** "Got it, en number onbathu ettu naalu onnu …" repeats the caller's spoken phone number verbatim in English. Read numbers back grouped, slowly, in Tamil (#49), never as the raw utterance.

**D7: the simulator wasn't built (C76).** `make call-replay` is just `eval_gate.py`, and `make call-sim` runs the M0′ unit tests. There's no cached synthetic Tamil audio (`evals/audio/`) and no persona runner. With a key, the live tests cover only a single utterance.

**D8: the concept audit is inflated.** 73 of 79 concepts map to **one** test, and one test (`test_m2_mandate_and_sandbox_email_whatsapp_channels`) "verifies" 7 concepts, including C66 (the durable pipeline) and C69 (the channel framework). The acceptance criteria merged in from the bundle aren't tied to tests. "Verified" currently means "a related test passed".

**D9: the citizen UI drifts from the approved design.**
- The live-call slip shows **editable text inputs** for issue and location. That's a form (I3); the slip should fill from speech, with an "Edit" per line.
- The header carries a three-button nav (Call, My requests, Type). The design has no nav on the call screen.
- The revision stamp shows "திருத்தம் 1" before anything is said.
- The dock labels wrap and truncate at 390 px ("படம் ·").
- No caption line.
- The body's root font is Inter.

## Verdict

Keep this build as the base going forward. The next iteration should fix D1–D9, in this order: D1 and D2 (gates), D3–D6 (conversation), D9 (UI), D7 (simulator), D8 (audit mapping). The corrective prompt is `PROMPT_ITERATION_4.md` in the bundle.
