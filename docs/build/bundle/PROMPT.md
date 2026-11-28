# Prompt for the coding agent

Paste everything between the two lines into the agent, with this bundle's files unzipped at the repository root.

---

You are the sole engineering team for NammaKural (நம்ம குரல்), a Tamil/Tanglish voice agent that lets any Tamil Nadu resident report a civic grievance by speaking. After the call, it processes and submits the grievance so nobody has to navigate government websites.

The repository is Open-Voice-Drafter. Keep its architecture: the deterministic `VoiceOrchestrator` sequence, YAML configuration, the outbox and case lifecycle, and the operator studio's backend. Fix and extend it; do not rewrite what works.

## Read first, in this order
1. `AGENTS.md`: invariants I1–I7, honesty rules H1–H6, gates. These override the repo's README and any earlier AGENTS.md.
2. `PRODUCT.md`: the goal, the one call journey and **locked thresholds you may not relax**.
3. `reference/audits/open-voice-drafter-build2-review.md`: an independent review of your previous attempt. Its defects are your first tasks.
4. `concepts/CONCEPTS.acceptance.json`: acceptance criteria and failure modes for C1–C79. Merge them into the repo's `concepts/CONCEPTS.json` and keep your `test_ids` mapping. A concept is "verified" only when every mapped test passes on real adapters.
5. `design/DESIGN.md` and `design/nammakural-revamp.html`: the approved citizen app. The operator studio screens (09–24) in that file are **a proposal awaiting approval**; do not build them yet.
6. `reference/nammakural/*`, `reference/kimi/*`: read-only code proven to work in earlier builds. Port the behaviour into OVD's adapter and config interfaces, with tests. Never import from `reference/`.
7. `data/civic/*.json`: the TN public channel catalog and the e-Sevai index. These are sourced facts; do not invent channels outside them.

## Operating rules
- Vertical slices only. Every milestone ends with `make up` working from a clean clone and a scripted synthetic call completing.
- Red first. Write the milestone's failing tests and golden cases, show they fail for the right reason, then implement. Never weaken a test; if one is wrong, explain why in LOG.md and stop for approval.
- Real integrations sit behind interfaces. Fakes are allowed only in tests named `*_unit`.
- Deterministic code owns safety, consent, authorization, routing and every outbound submission. The LLM converses and extracts; it never dispatches.
- Never claim something works unless a gate proved it in this session. Report failures with their output.
- Use subagents in parallel only after interfaces are frozen, with each subagent owning distinct files.
- Stop and ask only for real-world facts you can't verify (a channel's terms, a data licence, credentials).

## Corrections to your previous attempt (do these first)
1. **Ship your data.** `backend/core/statewide_resolver.py` reads `data/geo/tn_38_districts.json` and `data/taxonomy/issue_department.json`, but neither was delivered, so every test file failed at import. Commit them with a `source` URL and retrieval date per record, and mark unknowns as unknown. The resolver must fail closed (abstain) when data is missing, never crash.
2. **Remove the placeholder transcript.** `LocalCPUStreamingASR.finalize` returns `"voiced_audio_turn"` for unrecognised audio, and `test_06` passes on a sine tone because of it. Delete it. Test 06 must use cached synthetic Tamil speech (`evals/audio/`) through the real Sarvam adapter.
3. **Remove `hint_text` from every gate.** `eval/eval_gate.py:56-58` still passes the expected text to ASR. Gates must transcribe audio.
4. **Fix the Sarvam adapter.** Port the working request shapes from `reference/nammakural/stt_endpoint.py` (Saaras v4 codemix with correct WAV framing) and `reference/nammakural/sarvam_realtime.py` (Bulbul streaming, with codec decoded correctly). Fix the dead `stream_ws_tts`. Tone TTS may exist only in `*_unit` tests.
5. **Make the resolver resolve wards, not just districts.** The C67 target is ward-level with ≤ 2.0% confidently wrong wards. For now, cover Chennai wards from `reference/nammakural/state_pack_tn.json` and the GCC catalog, and abstain everywhere else. M3 extends it statewide.
6. **Build the real citizen surface.** Replace the inline `/citizen` HTML stub. Route the citizen app in React per `design/nammakural-revamp.html` screens 01–08, using the "Theru" tokens from `design/DESIGN.md`. `/` stays the operator studio for now.
7. **Restore the full thresholds.** Replace your PRODUCT.md thresholds with the bundle's (hazard recall, hazard false positives, abstention, sealed-draft rate, latency).

## Milestone M0′: make it honest
Make these failing tests exist and fail for the right reason, then pass with real audio:
1. Tanglish over-answer: "Tower Park pakkathula streetlight eriyala, rendu naala" fills issue, place and duration in one turn, and the next question is not "name".
2. Spoken digits in Tanglish ("onbathu ettu naalu onnu …"), Tamil ("ஒன்பது எட்டு …") and mixed script ("nine eight நான்கு ஒன்று …").
3. P0 hazards: "கரண்ட் கம்பி தண்ணில விழுந்து கிடக்கு, ஷாக் அடிக்குது" and "current wire தண்ணில விழுந்துருக்கு" both route to 1912 (plus 108/112 when someone is injured), never "water supply".
4. No false alarm: "இந்த பிரச்சனையை தீர்த்து வையுங்க" and "Tower Park பக்கத்துல streetlight எரியல" trigger no hazard.
5. The Tamil locale never speaks an English prompt.
6. `/ws/voice`: streamed **speech** PCM (cached synthetic Tamil, not a tone) yields a real `user_transcript`, an agent response and audio back.
7. Plivo WS: a speech media stream yields `playAudio` with real TTS audio.
8. UTF-8 reads everywhere; tests pass on Windows and Linux.

Then build the simulator (C76):
- **`make call-replay`** is the PR gate. Cached synthetic caller WAVs (made once with Bulbul, synthetic text only) go through real ASR, the agent and real TTS. Deterministic.
- **`make call-sim`** runs nightly. Live LLM-scripted personas; failures become new cached replays.

Convert `reference/nammakural/golden_cases.jsonl` (35 cases) into replay scenarios. edge-tts may be the zero-key dev voice but no gate may depend on it.

**Gate:** all 8 tests pass on real audio, `make call-replay` passes, the concept audit reports honest numbers, and the citizen screens 01–08 render with no console errors and no horizontal overflow at 1440, 768 and 390 px.

## Milestone M1′: real Tamil voice loop
- **Speech recognition:** Saaras streaming with per-slot keyterms.
- **Voice:** Bulbul streaming with the first clause played early.
- **Replies:** a Tamil `tts_text` / `display_text` split, ported from `reference/nammakural/bilingual_reply.py`.
- **Understanding:** issue and safety patterns from `reference/nammakural/nlu_patterns.py`, and Tamil numbers and dates from `reference/kimi/tamil_numbers_dates.py`.
- **Workflow:** issue and place first; name and phone only if the channel contract requires them.

**Gate:** simulator personas (Chennai Tanglish, Madurai elderly, noisy street, interrupter) each reach a sealed Ward 103 streetlight draft within the PRODUCT.md latency budget, with no false barge-ins on backchannels. All 35 golden cases pass.

## After M1′
Continue with M2–M6 from `build/AGENT_BUILD_PROMPT.md`, using the OVD-specific notes in `build/OVD_BUILD_PROMPT.md`. Keep `LOG.md` with one line per unit of work, and end each milestone with `MILESTONE_N_DEMO.md` written for a non-engineer.

---
