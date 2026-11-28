# Iteration 5 prompt (paste into the agent working in the build-4 repository)

---

Continue as the engineering team for NammaKural. Build 4 passes its own 47 tests and its gate reports 35/35. Then the owner made **10 real calls with Sarvam audio, and none of them produced a correct complaint.**
- The browser played static instead of speech.
- The caller couldn't interrupt by voice.
- Streets were made up, and a Madurai complaint went to a Chennai office.
- "சரி, சரி" sealed complaints.
- Corrections overwrote the complaint text.
- Calls never ended.
- No voice case was ever dispatched.

Read these first, in this order:
1. `reference/audits/open-voice-drafter-build4-live-trace.md`: live findings **L1–L46**, with evidence, the latency waterfall and the map from findings to concepts.
2. `reference/audits/open-voice-drafter-build4-review.md`: desk-review findings **E1–E10**.
3. `concepts/CONCEPTS.acceptance.json`: now 254 criteria. C66–C79 have criteria for the first time, and 17 concepts have a "Live:" criterion quoting the failure it must prevent.

`AGENTS.md` (I1–I7, H1–H6) and `PRODUCT.md` still apply.

## How to work this iteration
1. **Red first, from live evidence.** `golden/live_golden_cases.jsonl` holds 20 multi-turn cases written from the live failures (schema below). Add an `eval/live_golden.py` runner that drives them through `/v1/sessions/{id}/turn`. Every case must FAIL on build 4 before you change code; record that run. Then fix until they pass.
2. **Map every test to a criterion.** The concept audit must report, per acceptance criterion, which test id proves it. A concept is `verified` only when every criterion has its own passing test. A concept with 0 criteria is a configuration error, not `verified`. Delete the `min(passing tests, criteria)` counting.
3. **Never make a check pass by editing its input or the output it reads.** For example, `test_d4` strips agency names before checking for Latin text; delete that stripping.
4. **Use the live harness for audio.** `harness/` contains the launcher, tracer and call tester the owner used (`harness/README.md`). Use it with `SARVAM_API_KEY` set in `.env`. Its "harness changes" list is your defect list: after this iteration, the harness must run your build with **no** workarounds.

## Milestone A: audio path (blockers; nothing else matters if callers hear static)
- **L1:** request `output_audio_codec: "linear16"` from Bulbul's stream (verified: returns `audio/pcm`) and carry an odd trailing byte into the next chunk. Add a test that decodes a real Bulbul chunk as PCM16 and checks it's speech-like (zero-crossing rate < 0.3).
- **L2:** synthesise each reply once. `process_utterance` must not call `tts.synthesize_stream`; streaming belongs to the transport.
- **L3, L18:** speech-to-text receives only the detected speech segment plus about 300 ms of lead-in, never audio from while the agent was speaking, and never more than 30 s.
- **L6:** speech-to-text calls are async and non-blocking, with one buffer per session.
- **L7:** no speech-to-text request on trailing silence.
- **L4, L40:** end-of-turn hangover floor 600 ms (free text and addresses 900 ms), ceiling 1,500 ms; it must not shrink below the floor during a call. Long descriptions must not be cut at a 600 ms pause mid-sentence; use the semantic turn detector (C11).
- **L5, L17:** the server holds SPEAKING from the first audio chunk until the client sends `playback_finished` (add this message). Voice barge-in must work on every reply, not only P0. The client stops playback and drops queued chunks on the server's interruption message (C08).

## Milestone B: understanding and routing
- **E1, L22:** remove generic nouns from jurisdiction aliases. A district named in the utterance outranks any alias. CMWSSB only inside Chennai. Sewage or drainage on a road is `drainage_sewage`, not `water_supply`.
- **L9, L23:** never append a gazetteer street or "Ave/Road" to the citizen's place. `location_address` keeps the citizen's own words; ward and zone go in their own slots.
- **L24, L32:** the issue text is the complaint utterances only. Corrections, protests and place answers never overwrite `issue_description`. A place answer must not store filler ("அதான் சொல்லுவோம்ல") or replace detail with just the district.
- **L39:** Tamil-script and Latin-script place names resolve identically (வேலச்சேரி = Velachery).
- **L41:** no category without a stated problem. A noun in a place description ("road") is not an issue.
- **L26, E7:** durations accept digits from speech-to-text ("2 நாளா"), "நேத்துலேருந்து" and "3 நாள் ஆச்சு". Phone digits never fill a duration.
- **L43, L27:** pin speech-to-text to Tamil + English. Reject any transcript in another script (Gujarati, Devanagari…), then ask the caller to repeat. Replace the fixed `conf=0.9` with real confidence or a silence/noise check.
- **L44:** an English caller gets English replies (C45, mirror the caller's language).
- **L37, L20:** keyterms change with the conversation state, in Tamil script ("உறுதி"). The seal matcher accepts "முறுதி" and "முருதி".

## Milestone C: dialogue control
- **E2, L11, L21:** the read-back answer ("ஆமா", "ஆமாங்க", "seri") is separate from the seal. Only seal words ("உறுதி", "urudhi", "confirm" and their ASR variants) count toward the two confirmations.
- **L10, L25, L42:** a protest or "தப்பு", "இல்ல" after a read-back starts a repair: ask which part is wrong. Stop cues ("நிறுத்துங்க") work on final transcripts too. Never speak the same read-back more than twice; on the third failure, offer a human or typing (C31).
- **L12:** add an `end_call` tool. After a sealed case, closing words get a short goodbye and the call ends, with a `call_ended` event to the client.
- **L13:** greetings and mic checks get a short "கேக்குது, சொல்லுங்க".
- **L14, L19, L29, L30, L46:**
  - read-back = issue, place, since when, "சரியா?", under 8 s of audio;
  - one question per turn;
  - 0.75× pace only for digits (phone numbers, OTPs);
  - default pace 1.1;
  - cached audio for fixed phrases (seal prompt, completion, goodbye, P0 opener).
- **E5:** every agency and category has a Tamil spoken name. Tamil `tts_text` contains no Latin words except unavoidable proper nouns spoken as Tamil script.
- **L28, L35:** P0: emergency number first (under 8 s, normal pace), then ask where. A P0 always creates a case.
- **L45:** "connect a human" can be accepted by voice (`HUMAN_HANDOFF`).
- **L31:** `check_duplicate_cases` runs once, when issue and place are known, not on every turn.

## Milestone D: after the call
- **L15, L33, L34:** a case sealed over `/ws/voice` enters the outbox and is processed by a worker, not inside the request. The case is stored and dispatched on **its own** channel (the slot), never the process-wide `active_channel`. A channel id without a config is an error.
- **E3:** the final reply states the true outcome: a hand-off the citizen submits (portal link or 1913), sent with a receipt, or failed. Never "queued at the department" without a receipt. Sandbox modes never set `VERIFIED` or `submitted: True`.
- **E6:** redact phone numbers in stored agent text (`session_turns.agent_display_text`) as well as the caller's text.
- **L36:** audit every revision, seal, dispatch and outcome.
- **L38:** the petition has a formal Tamil and English body generated from the slots, and the correct subject/category; the raw transcript is kept separately.
- C66–C79 criteria in `CONCEPTS.acceptance.json` apply.

## Milestone E: citizen app (`/citizen`)
- **L8:** the citizen app has a real microphone: it streams PCM over `/ws/voice`, queues playback without overlap, interrupts by voice, has mute and end call, and posts playback start/finish for time-to-first-audio (C59). Delete the hardcoded "Anna Nagar Tower Park streetlight eriyala" button.
- **E9:**
  - bind the slip to backend data, with no hardcoded channel;
  - the mandate checkbox starts unticked;
  - show the issue in Tamil;
  - no concept codes in citizen copy;
  - Mukta Malar as the root font.
- Gate: `impeccable detect --json` returns `[]`; Playwright finds 0 console errors and 0 horizontal overflow at 1440, 768 and 390 px.

## `live_golden_cases.jsonl` schema
Each line is `{id, source[], turns:[{say, expect}]}`. `say` is sent as a final transcript. Expectation keys:

| Key | Meaning |
|---|---|
| `slots.X` | Equals the value |
| `slots.X~` | Contains the substring |
| `slots.X!~` | Contains none of the substrings (a string or a list) |
| `slots.X?` | Is present and non-empty |
| `slots.X!` | Is absent or empty |
| `confirmation_count`, `case_status`, `state`, `needs_disambiguation` | Equal the value |
| `case_status_in` | Is one of the values |
| `case_id?` | A case exists |
| `safety.priority` | The safety verdict's priority |
| `tts.tamil_only` | No Latin word of 3+ letters in `tts_text` |
| `tts.contains_any`, `tts.not_contains` | Substring checks |
| `tts.max_chars` | At most this many characters |
| `tts.differs_from_previous` | Not identical to the previous reply |
| `tts.reply_language` | `en` or `ta` |
| `questions_max` | Count of "?" |
| `ends_call` | The turn emitted `call_ended` |
| `store.no_10_digit_in_agent_text` | No 10-digit number in any stored agent text |
| `store.case_channel_equals_slot` | The case's channel matches its channel slot |
| `store.outbox_processed` | The case's outbox row has been processed |

Unknown keys fail the case: no key is silently skipped.

## Acceptance for build 5 ("90% gold")
1. All 20 live golden cases pass. All 35 + 3 earlier golden cases are checked on **every** expectation key (E4); the gate prints `unchecked: 0`.
2. `make call-replay` with `SARVAM_API_KEY`: synthetic Tamil audio for the 10 owner scenarios (`harness/tester.html` lists them) runs through `/ws/voice` with real speech-to-text and TTS. Report, per call: sealed or not, fully correct or not, English words in speech, and the latency from end of speech to first audio.
3. Latency at the server, median end of speech → first audio, ≤ 1,000 ms (the browser adds about 30–60 ms; the owner measures ≤ 1,200 ms in the browser).
4. The harness runs your build with no workarounds: delete each item from `harness/README.md`'s "Harness changes" list as you fix it.
5. The owner will then rerun the same 10 live calls. The target is **≥ 9 of 10 fully correct complaints**:
   - the right issue;
   - the caller's own place words;
   - the right office;
   - the issue text is the complaint;
   - Tamil-only speech;
   - the call ends with a goodbye;
   - the case is honestly dispatched or handed off.

## Out of scope
The operator studio (design screens 09–24). It gets revamped after build 5.

## Finish
Update LOG.md. Report, with raw output:
- the build-4 red run of `live_golden.py`;
- the green run;
- the gate, including `unchecked` counts;
- the per-criterion concept audit;
- `call-replay` results per call.

List anything you couldn't verify and why.

---
