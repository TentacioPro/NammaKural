# Customized build kit: Open-Voice-Drafter as the base

This tailors [AGENT_BUILD_PROMPT.md](AGENT_BUILD_PROMPT.md) to the second build, based on the findings in [open-voice-drafter-eval.md](../audit/open-voice-drafter-eval.md). The generic kit still defines concepts C66–C79. This file changes the starting point, the context and the first milestones.

## Strategy in one line

OVD has the right skeleton and fake organs; NammaKural has real organs and a messy skeleton. Make OVD's gates honest first, then transplant NammaKural's working Tamil voice loop and TN data into OVD's interfaces, then build what neither has (statewide routing, real channels, telephony, the feedback studio).

## Repository setup (one command)

`python docs/build/assemble_context.py D:\nammakural-v2` (run from D:\NammaKural) builds the tree
below automatically. It extracts only the named functions into reference/, writes a MANIFEST.md, and
writes a PRODUCT.md with locked thresholds.

```
nammakural-v2/                      <- new git repo, initialised from open-voice-drafter/
  (OVD tree as-is)
  PRODUCT.md                        <- from AGENT_BUILD_PROMPT.md constitution goal (create)
  AGENTS.md                         <- copy D:\NammaKural\AGENTS.md, keep I1–I7 + gates
  concepts/CONCEPTS.json            <- 65 tree-map concepts + C66–C79, status "unverified" for all
  reference/                        <- READ-ONLY. Agent may copy logic out, never import from here
    nammakural/
      sarvam_realtime.py            <- D:\NammaKural\backend\sarvam_realtime.py (Bulbul stream that works)
      stt_endpoint.py               <- the /api/stt function from backend\main.py (Saaras v4 codemix that works)
      tts_service.py                <- backend\tts_service.py (Tamil normalisation, voice pick, edge-tts fallback)
      bilingual_reply.py            <- _parse_bilingual_json, speech_fields, _tamil_prompt, split_tts_clauses
                                       from backend\agent_workflow.py
      nlu_patterns.py               <- _ISSUE_PATTERNS, life_safety_helpline, classify_semantic_vad from backend\nlu.py
      state_pack_tn.json            <- state_packs\tn.json
      golden_cases.jsonl            <- analytics\golden_cases.jsonl (35 multi-turn cases)
      GAP_MAP.md                    <- docs\architecture\END_TO_END_GRIEVANCE_FLOW_GAP_MAP.md
      specs_012_013.md              <- specs\012-*\SPEC.md + specs\013-*\SPEC.md
    kimi/
      tamil_numbers_dates.py        <- parse_tamil_numbers, parse_relative_date, REPAIR_DENYLIST only
    audits/                         <- the three docs\audit\*.md|html files from this repo
  data/civic/                       <- tn_public_catalog.json, tn_esevai_service_index.json (copy)
  design/                           <- DESIGN.md + frontend\mockups\nammakural-demo.html (copy)
```

Copy only the listed functions into `reference/`, not whole modules where noted. The agent gets proven behavior to port, not a shape to imitate.

## Constitution additions (append to Prompt 0 from AGENT_BUILD_PROMPT.md)

```text
Base repo: this is Open-Voice-Drafter. Keep its architecture: the deterministic VoiceOrchestrator
sequence, YAML configuration, the outbox and case lifecycle, the studio. Do not rewrite what works;
fix and extend it.

Honesty rules specific to this repo (these override anything in its README or audit script):
H1. No gate may pass on text the test itself supplies. hint_text ASR, tone TTS and any fixture
    shortcut are allowed only in unit tests named *_unit. Every gate in `make golden`, `make call`
    and eval_gate.py must push audio through a real ASR adapter and judge real TTS audio.
H2. eval/audit_65_concepts.py must derive each concept's status from named passing tests in
    concepts/CONCEPTS.json (concept -> test ids). Hardcoded counts or prose "verified_by" are banned.
H3. Tamil first. The default locale is Tamil/Tanglish. Every prompt the agent can speak lives in
    the locale file in Tamil Unicode (tts_text) plus a display form. English is a secondary locale.
H4. Ask for the issue and location first. Ask for name or phone only at the end, and only if the
    chosen channel's contract requires it. (I3)
H5. All file reads use encoding="utf-8". CI runs on Windows and Linux.

Reference code: reference/ holds proven code from earlier builds. Port behavior from it into OVD's
adapter and config interfaces with tests. Never import from reference/, and delete nothing there.
```

## M0′: Make it honest (replaces M0)

```text
Milestone 0 (prime). Turn OVD's self-certification into real gates before adding features.

Red first: add these failing tests, taken from an independent probe of this repo
(see reference/audits/open-voice-drafter-eval.md):
  1. Tanglish over-answer: "Tower Park pakkathula streetlight eriyala, rendu naala" fills issue,
     location and duration in one turn and the next question is not "name".
  2. Spoken digits: "onbathu ettu naalu onnu …" (Tanglish), "ஒன்பது எட்டு …" (Tamil) and the
     mixed-script "nine eight நான்கு ஒன்று …" fill DIGITS slots.
  3. P0 hazard: "கரண்ட் கம்பி தண்ணில விழுந்து கிடக்கு, ஷாக் அடிக்குது" and the mixed-script
     "current wire தண்ணில விழுந்துருக்கு" trigger the electrical P0 route: 1912, plus 108/112 when
     someone is injured. Never "water supply".
  4. No false alarm: "இந்த பிரச்சனையை தீர்த்து வையுங்க" and "Tower Park பக்கத்துல streetlight எரியல"
     trigger no hazard. Match Tamil hazard terms on word or morpheme boundaries, never substrings like "தீ".
  5. The Tamil locale never speaks an English prompt.
  6. /ws/voice: streamed user_audio_chunk PCM produces a user_transcript without any client text.
  7. The Plivo WS: a media stream produces agent audio back (playAudio events).
  8. The YAML-reading test passes on Windows.
Then: build the synthetic caller simulator (C76) in two modes:
  - `make call-replay` (PR gate, deterministic): cached synthetic caller WAVs under evals/audio/
    go through real ASR, the agent and real TTS. Same audio every run.
  - `make call-sim` (nightly and pre-release): live LLM-scripted personas voiced by Sarvam Bulbul.
    Failures become new cached replays.
Convert reference/nammakural/golden_cases.jsonl into replay scenarios. Rewrite eval_gate.py and the
concept audit under H1 and H2. Thresholds come from PRODUCT.md and must not be relaxed.
Gate: all 8 tests exist and fail for the right reason, the simulator runs, and the audit now
reports honest, low numbers. Commit that baseline; it's the truth we improve from.
```

## M1′: Real Tamil voice loop (replaces M1)

```text
Milestone 1 (prime). Make tests 1–8 from M0′ pass with real audio.
- ASR: Sarvam Saaras v4 codemix over the streaming WebSocket, falling back to REST with proper
  WAV framing. Port the working request shape from reference/nammakural/stt_endpoint.py. Inject
  state-scoped keyterms per slot. Wire it into /ws/voice and the Plivo WS so audio frames feed ASR,
  finals feed process_utterance, and replies stream back as audio.
- TTS: Sarvam Bulbul streaming. Port reference/nammakural/sarvam_realtime.py and decode the codec
  correctly. First clause plays before the rest is synthesised. Keep edge-tts (from
  tts_service.py) as the zero-key local-dev voice so it still speaks real Tamil, never tones.
  edge-tts is an unofficial online endpoint, so no CI gate may depend on it: replay gates use
  cached audio.
- Tamil reply generation: port the bilingual display_text/tts_text contract from
  reference/nammakural/bilingual_reply.py into OVD's LLMAdapter and the locale prompts.
- NLU: port issue patterns and life-safety rules from reference/nammakural/nlu_patterns.py and
  Tamil numbers and dates from reference/kimi, into OVD's entity graph and vocab pack.
- Workflow: reorder per H4. Make name and phone channel-conditional.
- UI: the citizen call surface only (design/ plus the UI section of reference/audits/voice-gap-assessment.html).
  The 5-workspace studio becomes the operator console behind auth.
Gate: simulator personas (Chennai Tanglish, Madurai elderly, noisy street, interrupter) each reach
a sealed Ward 103 streetlight draft. Report median and P95 speech-end-to-first-audio. No false
barge-ins on backchannels. 35 ported golden cases pass.
```

## M2–M6

Use them as written in [AGENT_BUILD_PROMPT.md](AGENT_BUILD_PROMPT.md), with these OVD-specific notes:

- **M2 (post-call):** extend the existing `PostCallOutboxWorker`, don't replace it. Add channel YAMLs in `config/channels/` generated from `data/civic/tn_public_catalog.json` (start with `gcc_pgrs`, CM cell email and 1913 WhatsApp). Add the mandate record (C70) to the case and add `delivery_mode: email` with sandbox recipients.
- **M3 (statewide):** OVD's `vocab_packs` and `jurisdictions` aliases become generated artefacts compiled from `data/geo` and `data/taxonomy`. OVD's `vocab_trainer/compiler.py` is the place to do it.
- **M4 (telephony):** finish the Plivo path that M1′ made audible. Add an 8 kHz narrowband persona set to the simulator.
- **M5 (feedback studio):** OVD already has `/qa/promote/{session_id}` and listening-rubric endpoints. Make a flagged turn become a golden simulator scenario that `make call` enforces.

## What you do

1. Create the repo layout above and fill `.env` with `SARVAM_API_KEY`.
2. Paste Prompt 0 with the additions, then the M0′ prompt. Read the honest baseline report it produces.
3. Run M1′. Then make real calls from your phone and laptop and flag turns.
4. Approve the M3 data spot-check. From M5 on, your job is calling and flagging.
