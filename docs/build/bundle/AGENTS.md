# AGENTS.md: NammaKural v2 (Open-Voice-Drafter base)

These rules supersede any other AGENTS.md or README in this repository.

## Invariants
- **I1 No portal automation.** Never automate government logins, OTPs or CAPTCHAs, and never relay a citizen's OTP. Submit only through channels that accept a representative's submission (official email, WhatsApp queues, helplines, partner APIs) with the citizen mandate attached, or hand off a pre-filled form for the citizen to finish.
- **I2 Code over LLM.** Deterministic code decides safety, consent, authorization, routing and dispatch. A submission needs a sealed draft: two spoken confirmations bound to the current revision.
- **I3 Ask only when needed.** No upfront form. Issue and place first; name and phone only when the channel contract requires them.
- **I4 No secrets or real PII.** No API keys, real phone numbers, OTPs, real transcripts or real audio in the repo. Synthetic data only.
- **I5 Isolation.** Work only inside this repository.
- **I6 Verified quality bar.** UI work is done only when the gates below pass.
- **I7 No bureaucratic UI.** No dropdown walls, no portal-style layouts, no timeout traps. The citizen app follows `design/DESIGN.md`.

## Honesty rules
- **H1** No gate may pass on text the test supplies. `hint_text`, placeholder transcripts (for example `"voiced_audio_turn"`) and tone TTS are allowed only in tests named `*_unit`.
- **H2** Concept status comes only from mapped `test_ids` that ran and passed. Concepts without tests are reported as untested, with totals.
- **H3** Tamil first. The default locale is Tamil/Tanglish; every spoken prompt has a Tamil Unicode `tts_text`.
- **H4** Issue and place first (I3).
- **H5** Every file read and write passes `encoding="utf-8"`. CI runs on Windows and Linux.
- **H6** Ship what you depend on. Every data file the code reads is committed with its source and retrieval date. Missing data makes the feature abstain, never crash.

## Gates (all must pass to finish a milestone)
- `make test`: unit and integration tests.
- `make golden`: all golden cases on real adapters.
- `make call-replay`: cached synthetic Tamil caller audio through real ASR, agent and TTS, scored against PRODUCT.md thresholds.
- `make ui-check`: Playwright, with 0 console errors and 0 horizontal overflow at 1440, 768 and 390 px.
- `make up` from a clean clone.

## Working files
- `LOG.md`: append one line per unit of work: date, what, files, gate results.
- `MILESTONE_N_DEMO.md`: a demo script for a non-engineer, saying what they should hear and see.
- `reference/` is read-only. Port behaviour from it; never import it.
