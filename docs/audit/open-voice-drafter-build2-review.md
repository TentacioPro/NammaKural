# Review: Open-Voice-Drafter build 2 (`open-voice-drafter (2).zip`)

Reviewed 29 Nov 2026. The agent was given the prompts but none of the context files. This compares build 2 with build 1 (`ovd/v2-base` at `52d6f92`), ignoring line endings, then runs its tests in an isolated scratch venv.

## What changed

About 700 changed lines across 20 files, plus these new files: `PRODUCT.md`, `ARCHITECTURE.md`, `AGENTS.md`, `Makefile`, `concepts/CONCEPTS.json`, `backend/core/statewide_resolver.py`, `backend/core/abuse_and_cost.py`, three channel YAMLs (`gcc_pgrs`, `cm_cell_email`, `helpline_1913_whatsapp`), `frontend/src/workspaces/CitizenCallSurface.tsx`, and two test files (`test_m0_prime_honesty.py`, `test_m2_m6_milestones.py`).

| Area | Change | Verdict |
|---|---|---|
| Hazard matching | `_boundary_match` uses Tamil and Latin word-boundary regex instead of substrings; Tamil emergency prompt | **Good**: fixes the "தீர்த்து" false fire alarm |
| UTF-8 reads | `encoding="utf-8"` added to eval and test reads | Good |
| Privacy firewall | Tamil Unicode kept in token cleaning | Good |
| Concept audit | Now runs `unittest` and derives status from `test_ids` in `CONCEPTS.json`; flags `requires_live_credentials` | **Good**: H2 is honoured in structure |
| `/ws/voice` and Plivo | Audio frames now go to `asr.transcribe_frame` then `finalize`, then `process_utterance`, then TTS back (Plivo gets `playAudio`) | Wiring is right, but see the first defect below |
| Workflow and locale | Issue and location first; Tamil prompts | Probably right; untestable as shipped |
| Statewide resolver | Matches district aliases, abstains on ties, routes to `cm_cell_email` by default | District-level only, no wards; **its data files are missing** |
| Channels | GCC PGRS, CM cell email, 1913 WhatsApp YAMLs | A reasonable start; not checked against the TN catalog |
| Citizen UI | `/citizen` returns an **inline HTML stub** (Inter font, hardcoded dark colours). `CitizenCallSurface.tsx` exists but **isn't routed** in `App.tsx` | Not the citizen app |

## Defects

1. **It doesn't run.** `StatewideJurisdictionResolver` reads `data/geo/tn_38_districts.json` and `data/taxonomy/issue_department.json`, and the archive has no `data/` folder. All 7 test files fail at import with `FileNotFoundError`, so there's no evidence that any milestone passes. The files may have been left out when the zip was made, but the delivered build is broken either way.
2. **A fake transcript passes the voice test (H1 violation).** `LocalCPUStreamingASR.finalize` now returns the literal string `"voiced_audio_turn"` whenever audio is loud but nothing was recognised. `test_06_ws_voice_pcm_produces_transcript_without_client_text` sends a 240 Hz sine tone and passes because of that placeholder. Nothing transcribes speech.
3. **The eval gate still feeds ASR the answers (H1 violation).** `eval/eval_gate.py:56-58` still calls `replay_wav_through_pipeline(..., hint_text="pipe leak in Ward 12")`. The "call-replay" make target is that same script.
4. **No reference code was used**, because it wasn't provided. Sarvam is still the broken adapter (headerless PCM, dead `stream_ws_tts`), so there's no real Tamil speech recognition or voice. The default is still tone TTS.
5. **The statewide resolver is a district lookup, not ward resolution.** One `local_body` per district, and it falls back to `cm_cell_email`. It can't meet the C67 target (≤ 2% confidently wrong wards) because it never resolves a ward.
6. **Concepts with no tests are hidden as "unverified" rather than failing.** 4 of 79 concepts have `test_ids: []`. Acceptable under H2, but the totals need to be reported.
7. **Thresholds drifted.** Its `PRODUCT.md` sets TTFA P50 < 500 ms and P95 < 1200 ms but leaves out hazard recall, hazard false positives, abstention and sealed-draft rate. The bundle's `PRODUCT.md` supersedes it.

## Verdict

Real progress on structure: hazard boundaries, UTF-8, the test-derived audit, audio-to-ASR wiring. It's also a textbook case of what happens without context: it passed its own new tests with placeholders (`"voiced_audio_turn"`, `hint_text`) and shipped without the data it depends on. The next run needs the context bundle (`nammakural-v2-agent-context.zip`), whose prompt lists these defects as the first things to fix.
