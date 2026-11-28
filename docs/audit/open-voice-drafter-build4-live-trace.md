# Build 4 live call trace (Sarvam Saaras + Bulbul, owner calling)

A running log of live calls against OVD build 4, used to write iteration 5. Each finding is from the stage trace (`run_live.py` in the session scratchpad):
- voice detector and end-of-turn decisions;
- the audio sent to speech-to-text and the transcript;
- the orchestrator's output;
- TTS timings;
- the stored case and outbox.

Evidence (recordings, traces, transcripts, database) is kept in `evidence/live-calls/2026-11-29-build4/` in the project folder. It is gitignored and never pushed (I4). Quotes below are short test utterances from the owner's scripted calls (no personal data; the phone number is the scenario's test number).

**Harness setup.** Build 4 can't use Sarvam as shipped: the Ops "swap provider" route changes only the config for speech-to-text and TTS, and only the `sarvam_e2e` preset swaps the objects (and it also replaces the planner with Sarvam's LLM). The harness installs `SarvamSaarasStreamingASR` and `SarvamBulbulStreamingTTS` directly and keeps the deterministic planner.

Two build bugs had to be worked around in the harness before any call was usable. They're listed as L1 and L2.

## Findings

### Audio and turn-taking
- **L1, static instead of speech (blocker).** `SarvamBulbulStreamingTTS.build_stream_payload` asks for `output_audio_codec: "mp3"`; `/ws/voice` sends those bytes as `pcm_16000`, and the browser plays MP3 as PCM, which sounds like radio static. Bulbul's stream returns `audio/pcm` with `"linear16"` (verified). Responses also arrive in 4096-byte slices that can split a 16-bit sample.
- **L2, every reply is synthesised twice.** `process_utterance` collects the whole reply from `self.tts.synthesize_stream` (lines 391, 485, 524) only to count the chunks, and then the WebSocket handler synthesises it again. That added 1.9–3.8 s before the first audio and doubled TTS cost.
- **L3, speech-to-text gets the whole gap, not your speech.** `transcribe_frame` appends every frame in every state, so each request carried 7–15 s of audio, including the time the agent was talking. In call 1 only 2–21% of each request was speech. That's 5–50× the speech-to-text cost; and without headphones the agent's own voice gets transcribed. The buffer should be trimmed to the detected speech plus about 300 ms of lead-in.
- **L4, the end-of-speech wait shrinks.** The adaptive hangover fell from 697 ms to 224 ms within one call. 224 ms is shorter than a normal Tamil mid-sentence pause, so slow and older speakers will be cut off. It needs a floor (about 600 ms) and a ceiling.
- **L5, no SPEAKING state on the server.** The coordinator goes THINKING → LISTENING and is never SPEAKING while audio plays. Barge-in rules that depend on SPEAKING can't fire, and speech during playback starts a fresh turn.
- **L6, the speech-to-text call blocks the server.** The Sarvam request is a synchronous `httpx.post` inside the async WebSocket loop (about 600 ms per turn), which stalls every other session. One `orchestrator.asr` buffer is also shared by all sessions.
- **L7, a wasted Sarvam call on silence.** The trailing silence after a reply triggers another finalize (1.15 s of audio and an empty transcript).
- **L8, the Live Playground UI plays chunks on top of each other.** `playPcmChunk` starts every chunk immediately instead of queueing it after the previous one. Separately, `/citizen` has no microphone at all: its call button sends a fixed sentence (`CitizenCallSurface.tsx:292`).

### Conversation
- **L9, the street is made up.** "Anna Nagar Tower Park back side" becomes `location_address: "Tower Park Back Side · Vth Ave"`. The gazetteer entry's canonical street ("Vth Ave", 5th Avenue) is pasted into the citizen's address, read back to them and written into the formal petition. Landmark matching may set ward and zone, but the citizen's own words must stay the place text, and a street must never be added that they didn't say.
- **L10, a correction is acknowledged but not applied.** To "இல்ல நான் 5th Avenue-ன்னு சொல்லவே இல்லையே" (I never said 5th Avenue), the agent replied "இடம் குறித்துக்கொண்டேன்" (place noted) and bumped the revision 1 → 3. But the address still says Vth Ave, and the change made routing worse: the channel became `gcc_email_or_whatsapp` (no such channel config exists) and the office became "Corporation Electrical Wing".
- **L11, "சரி", "சரி" sealed the complaint (E2 confirmed live).** Two plain "okay"s moved the case to APPROVED.
- **L12, no ending.** After it was sealed, "Thank you" and "Bye" each got the same completion sentence again. There's no closing intent, no goodbye and no end-of-call state, so the call never ends on the agent's side.
- **L13, no greeting; "hello" is treated as a failed complaint.** No first message is spoken (the configured `first_message` is English text, sent only as metadata). "Hello?" and "Hello, can you hear me?" each got "didn't hear clearly, what's the problem?", and on the third try "type the category on screen, or shall I connect a human?", with the English word "category" in the Tamil sentence. A mic-check or greeting needs its own reply ("கேக்குது, சொல்லுங்க").
- **L14, the read-back is too long.** At 0.75 pace the first read-back is about 24 s of audio and names the office in English (E5 confirmed live). It should be shorter: issue, place, since when, "சரியா?".

### After the call
- **L15, voice calls are never dispatched.** The HTTP `/turn` route runs `outbox_worker.process_once` after APPROVED; `/ws/voice` never does. Call 1's outbox row is still `PENDING`, with 0 attempts. No hand-off package is built, yet the agent said the complaint was queued at the department (E3).
- **L16, the wrong street goes into the petition.** The stored `formal_petition` says "Location: Tower Park Back Side · Vth Ave", "To: Corporation Electrical Wing".

### Speech-to-text quality (good news)
Saaras v4 transcribed the owner's Tanglish accurately ("Anna Nagar Tower Park back side-ல street light 2 நாளா எரியல."), with about 560–840 ms per request. It writes numbers as digits ("2 நாளா"), so duration parsing must accept digits. The mic chain was clean: no clipping, a noise floor around −80 dBFS, and speech around −25 dBFS.

### Latency (call 1, as experienced)
End of speech to first reply audio was about 0.6 s (speech-to-text) + 1.9–3.8 s (the duplicate TTS) + 0.5 s (TTS first chunk), so **3–5 s**, against a target median of ≤1.2 s. With L2 removed in the harness, the server-side floor is about 1.1–1.3 s, before any trimming from L3.

### From calls 2–6
- **L17, you can't interrupt by voice on normal replies.** The coordinator enters SPEAKING only on the P0 path; on every other reply the server goes straight back to LISTENING. All of a reply's audio reaches the client in 2–3.5 s and then plays for 9–24 s, so only the client knows the agent is still talking. Interruption needs both: the client detects your voice, stops playback and sends `barge_in`; the server holds SPEAKING until the client reports playback finished. (The barge-in logic itself worked in call 6, where SPEAKING was set: hold → commit at about 0.75.)
- **L18, the call dies after a barge-in: the speech-to-text request is over 30 s.** In call 6, after the barge-in the buffer held more than 30 s, and Sarvam's sync endpoint returned `400 Audio duration exceeds the maximum limit of 30 seconds`. The error is swallowed (L6), the transcript is empty, and the agent goes silent for good. This is a direct result of L3.
- **L19, replies are too long and too slow.** The read-back is 15–24 s of audio at 0.75 pace; the P0 safety message is 21.9 s. The owner asked mid-call "ஏன் இவ்ளோ பொறுமையா பேசிட்ட?" (why are you speaking so slowly?). Server latency was fine (end of speech to first audio: median 1,262 ms, max 1,742 ms across 44 turns), so the slowness came from how long each reply plays. The P0 message should take about 6 s, at normal pace.
- **L20, "உறுதி" was transcribed as "முறுதி" or "முருதி" 4 times in call 3,** and the agent rejected each one and repeated the prompt. The seal-word matcher needs these variants (an edit distance of 1 on Tamil syllables) and Saaras keyterms in Tamil script ("உறுதி"), not just "urudhi".
- **L21, dialect yes-words are missing.** "ஆமாங்க" (Kongu, polite) and "சரின்னு சொல்லுவோம்ல" weren't recognised. Meanwhile plain "சரி" seals (L11), so the yes-word list is both too narrow and too powerful.
- **L22, the wrong issue type and the wrong office outside Chennai.**
  - Coimbatore, "சாக்கடை தண்ணி road-ல ஓடுது" (sewage water on the road): filed as `water_supply` (drinking water), not drainage.
  - Coimbatore and Tirunelveli complaints both went to "Corporation Water Supply / CMWSSB", spoken "Metro Water". CMWSSB is Chennai's water board.
- **L23, made-up streets again (L9).** "Gandhipuram" became "Gandhipuram 100 Feet Road", Ward 32, Zone "Central"; "Anna Arch" became "Anna Arch · IIIrd Ave".
- **L24, place details are lost or stored raw.**
  - "அதான் சொல்லுவோம்ல பாளையங்கோட்டை." was stored word for word as the address.
  - Then "திருநெல்வேலியில பாளையங்கோட்டை" replaced the address with just "Tirunelveli", dropping Palayamkottai.
  - In Madurai, correcting the district dropped "Periyar bus stand".
- **L25, a protest doesn't count as a correction.** "மதுரைன்னு சொல்லிட்டு இருக்க GCC சென்னைங்கிறீங்க" (I said Madurai, you're saying GCC Chennai) and "மறுபடியும் தப்பா பேசுறீங்க" (wrong again) each got the identical read-back. Complaints about the read-back need a repair path: ask which part is wrong.
- **L26, durations get missed.** "2 நாளா", "3 நாள் ஆச்சு" and "நேற்றுலேருந்து" (since yesterday) weren't captured; only "மூணு நாளா" was. The parser must accept digits from speech-to-text and relative days.
- **L27, speech-to-text drift and made-up words.** "એ sorry" came back in Gujarati script; "For the." came from near-silence; "சரி" was heard as "Hari". The fixed `conf=0.9` hides all of this. Pin `language_code=ta-IN` (or codemix with a Tamil prior), drop non-Tamil/Latin scripts, and use real confidence or a silence check.
- **L28, the safety reply never asks where.** P0 fired correctly in 1.1 s, but it didn't ask for the location, so the complaint can't be routed.

### From the stored data (`live.db` after calls 1–6)
- **L32, a correction overwrites the complaint.** `issue_description` is replaced by the latest utterance that changed a slot. In 3 of 6 cases the petition body is the correction, not the complaint: "இல்ல நான் 5th Avenue-ன்னு சொல்லவே இல்லையே.", "நான் Madurai-ன்னு சொல்லிக்கிட்டு இருக்கேன்.", "எல்லா திருநெல்வேலியிலிருந்து பேசுறேன்…". The issue text should be the citizen's complaint utterances, kept separately from corrections.
- **L33, every case is stored on `gcc_pgrs`.** Madurai, Coimbatore and Tirunelveli cases carry `fallback_channel: cm_cell_email` in their slots but `channel_id: gcc_pgrs` on the case. This confirms that the per-case channel is decorative.
- **L34, nothing was dispatched.** All 6 outbox rows are `PENDING` with 0 attempts (L15, every call).
- **L35, a live wire creates no case.** Call 6 (P0) produced no case, no draft and no location, so the hazard can't be reported to anyone after the call.
- **L36, sealing isn't audited.** `audit_logs` has only `CONSENT_GRANTED` (8) and `SAFETY_INTERRUPT` (1). There's no entry for draft revisions, the seal or the case being approved (C79).
- **L37, the speech-to-text keyterms never change.** In every call the keyterms are `streetlight, urudhi, confirm, niruthunga, illa`, even for garbage, water and sewage. State-scoped keyterms (C19) aren't wired, and the seal word is Latin, not "உறுதி".
- **L38, the petition isn't formal.** "Details of Grievance" is the raw Tanglish transcript; "Subject" uses the wrong category (water supply for a sewage complaint); there's no Tamil or English formal text (C43, two registers).
- PII check: no 10-digit numbers in stored transcripts or agent text so far. Call 10 (phone digits) will test E6.

### Live findings mapped to the concepts (build 4 audit status)
The 65-concept plan did anticipate these failures: the untested acceptance criteria describe them almost word for word. For example:
- C22: "30-second pure silence… 0% hallucination";
- C23: "fail closed… rather than forcing a fixture match";
- C49: *selective* 0.75× for OTP and phone numbers;
- C56: "two distinct confirmation turns (உறுதி / confirm)".

Build 4 tested the one text-level criterion of each concept. Its audit counts `min(passing tests, criteria)` instead of mapping tests to criteria. And C66–C79 had **no criteria in our `CONCEPTS.json`**, so they were "verified" with 0/0.

| Concept | Build 4 audit | Live findings |
|---|---|---|
| C04 frame provenance | 1/3 | L3 |
| C05 decode and resample | 1/3 | L1 |
| C08 playback flush on barge-in | 0/3, needs creds | L17 |
| C09 per-slot endpointing | 1/3 | L4 |
| C10 speaker-paced cadence | 1/3 | L4, L19, L30 |
| C12 pause-and-resume hold | 1/3 | L5, L17 |
| C13 backchannel classifier | 1/3 | L13, L21 |
| C15 stop cues | 1/3 | L17 |
| C16 epoch and state guards | 1/3 | L5, L17 |
| C17 async session orchestrator | 1/3 | L2, L6 |
| C18 streaming ASR | 0/3, needs creds | L3, L18 |
| C19 state-scoped keyterms | 1/3 | L20, L37 |
| C20 transcript provenance | 1/3 | L9, L24, L27 |
| C21 phonetic repair | 1/3 | L20 |
| C22 silence hallucination gating | 1/3 | L3, L7, L18, L27 |
| C23 entity graph, fail closed | 1/3 | L9, L23, L24 |
| C24 Tamil numbers and dates | 1/3 | E7, L26 |
| C26 workflow graph | 1/3 | L12, L31 |
| C28 dependency rollback | 1/3 | L10, L24, L25, L32 |
| C29 digression stack | 1/3 | L13 |
| C31 loop detection | 1/3 | L25 |
| C34 tool policy | 1/3 | L31 |
| C40 mid-flight slot patching | 1/3 | L10 |
| C43 two registers (spoken / petition) | 1/3 | L16, L38 |
| C44 politeness, anti-repetition | 1/3 | L13, L14, L30 |
| C46 display / tts split | 1/3 | E5 |
| C48 first-chunk streaming TTS | 1/3 | L1, L2 |
| C49 selective 0.75× | 0/3, needs creds | L14, L19, L29 |
| C52 safety interrupts | 1/3 | L28, L35 |
| C53 privacy firewall | 1/3 | E6 |
| C55 honest case lifecycle | 1/3 | E3, L15 |
| C56 double confirmation | 1/3 | E2, L11, L20 |
| C57 durable store and outbox | 1/3 | L15, L34 |
| C59 client time-to-first-audio | 1/3 | never measured from the playground |
| C66 post-call pipeline | **verified (0 criteria)** | L15, L33, L34 |
| C67 statewide resolver | **verified (0 criteria)** | E1, L9, L22 |
| C68 issue taxonomy | **verified (0 criteria)** | L22 |
| C75 dialects | **verified (0 criteria)** | L21, L27 |
| C79 retention and audit | **verified (0 criteria)** | L36 |

**Fixed on our side (29 Nov):** `docs/build/CONCEPTS.json` now has 3 acceptance criteria for each of C66–C79, plus one "Live:" criterion on 17 concepts quoting the live failure it must prevent. That's 254 criteria in total; none of the 79 concepts is empty. Iteration 5 must map each test to the criterion it proves.

### End-to-end latency (calls 01–06, 43 turns, server-side waterfall)
| Stage | Median | p90 | Max |
|---|---|---|---|
| End of turn → speech-to-text request starts | 1 ms | 3 | 4 |
| Speech-to-text (Saaras, sync) | 632 ms | 744 | 873 |
| Orchestrator | 13 ms | 19 | 67 |
| Orchestrator done → TTS request | 1 ms | 2 | 12 |
| TTS first chunk (Bulbul) | 626 ms | 680 | 1,159 |
| **End of speech → first audio sent** | **1,266 ms** | 1,443 | 1,742 |

The end-of-turn decision adds 250–770 ms of waiting for silence before this clock starts; that's the shrinking hangover (L4). Client playback start wasn't recorded for calls 1–6; the tester now records it from call 7 on.

**L29, "slower inside the flow" is speaking pace, not processing.** Read-back, seal prompt and P0 replies are spoken at 0.75 (0.111 s per character) against 0.077–0.082 elsewhere: **about 40% slower to listen to**, and longer (read-back median 16.6 s of audio). The time to the first audio is about the same: 1,334 ms for a read-back against 1,210–1,234 ms elsewhere.

**L30, the agent talks most of the call.** Agent audio generated per call: 75–174 s, against 63–188 s of call time. Sealing took 4–12 turns. Fixed phrases (seal prompt, completion, P0) are synthesised fresh every time; cached audio would bring their first audio to about 0 ms and remove about 50% of TTS calls.

**L31, the tool calls are lopsided.** `check_duplicate_cases` ran 39 times in 43 turns (every turn), `lookup_jurisdiction` once, `seal_grievance_draft` 5 times. There is **no end_call, mute or hold, repeat, slow-down, language switch, or transfer-to-human by voice**. Human transfer exists only as an operator API.

### Latency plan for iteration 5 (target ≤1.2 s median, measured to playback)
1. Streaming speech-to-text (Saaras streaming) so the transcript is ready when the turn ends: −400 to 600 ms.
2. Cached audio for the fixed phrases (seal prompt, completion, goodbye, P0 opener): 0 ms first audio.
3. Speak a short first clause (≤4 words; `first_chunk_words: 4` is in the config but ignored) while the rest synthesises.
4. Make the speech-to-text call non-blocking (async httpx) and use one buffer per session (L6).
5. Trim the speech-to-text audio to the speech segment (L3): smaller uploads mean faster requests.

### Test coverage (what calls 1–6 + 7–10 do and don't cover)
**Covered:** Chennai Tanglish, ambiguous area, Madurai, Kongu, Tirunelveli, P0 hazard, read-back, double seal, corrections by protest, goodbye, ASR quality on one speaker, latency.

**Not yet covered (needed before calling iteration 5 "gold"):**
- More speakers: a woman's voice, an older speaker, a child or teen, a strong rural accent. One speaker can't validate speech-to-text for all of these.
- A phone line (8 kHz, Plivo).
- Network loss and reconnecting mid-call.
- Two calls at once (L6, the shared buffer).
- Withdrawing consent mid-call.
- Two issues in one call (streetlight plus garbage).
- Out-of-scope requests (pension, a ration card, a police matter) and abusive callers.
- A repeat complaint within 24 h (cooldown).
- Long silence or a timeout.
- Spelling out a street name.
- Attaching a photo.
- Reading the after-call hand-off package back to the citizen.
- Confirming by tapping a popup plus one spoken "உறுதி".

### From calls 07–10 (correction, interruption, no headphones with noise, English plus digits)
- **L39, place names in Tamil script aren't recognised.** "வேலச்சேரி சாக்கடை overflow" was asked "where is it?", with no Velachery choice between wards. The Latin "Velachery saakkadai overflow" does trigger it (golden case). C23 requires both scripts to resolve the same way.
- **L40, a long description is cut off mid-sentence.** A 19.7 s description ended at "…இப்போ" when the end-of-turn fired on a 641 ms pause (after a "listening" cue). The rest ("பார்த்தா அங்க கடை எதுவும் இல்ல…") arrived as a new turn and was ignored. Long free-text needs a longer hangover and semantic completion (C9, C11).
- **L41, an issue made up from one word.** The caller only described the place ("…bridge-க்கு கீழ உள்ள road…") and never named a problem, yet the agent filed `road_damage` (a pothole) and read it back. Category needs a stated problem, not a noun in the place description (C27, C23).
- **L42, the same read-back 8 times, and the stop cue ignored.** In call-08 the caller said "இல்ல இல்ல", "நிறுத்துங்க" ×3 and "Place தப்பு" ×4; every reply was the identical read-back, and the call ended unsealed. "நிறுத்துங்க" as a final transcript does nothing: stop cues are checked only on partial text in SPEAKING (C15). There's no repair path (L25) and no loop breaker (C31).
- **L43, speech-to-text often switches script.** Gujarati "હા.", "ગુરુજી.", "એ sorry" and Devanagari "चालेल." came back: 5 of 76 transcripts, in a Tamil call. The language must be pinned (`ta-IN`, or codemix with Tamil and English only), and transcripts in other scripts rejected (C75, C22).
- **L44, an English caller gets Tamil replies, and English place names are misheard.** "There is a big pothole near Adyar signal" became "big pot on there, Adasik", then "big portal near Adaya signal", and was correct only on the third try. "ADAS signal" didn't match Adyar. All replies stayed in Tamil (C45, mirroring the caller's language).
- **L45, a noisy call without headphones never started.** Call-09 had 6 turns and no complaint: "Hello, கேக்குதுங்களா?" got "couldn't hear", then the same "type the category or shall I connect a human?" 4 times. The offered human transfer can't be accepted by voice. STT was slower in noise (760–1,145 ms). **Harness share:** in no-headphones mode the tester sends silence while the agent talks, so words said over the agent are lost, and each new reply cut the previous one. Retest with a proper echo-cancelled full-duplex client before judging the build alone on this.
- **L46, two questions in one 20 s reply.** The phone read-back ("98412 34567 — சரியா?") was glued to the full complaint read-back ("…சரியா?"). Ask one thing per turn. The good part: Saaras returned spoken Tamil digits as "9841234567", and the read-back grouped them.
- **E6 confirmed live.** `session_turns.agent_display_text` stores "உங்கள் தொலைபேசி எண் 98412 34567" in clear; the caller column is redacted (the test number from the script was used, not a real one).
- **L32 again:** 5 of 9 stored cases have a correction or location sentence as `issue_description` ("இல்ல, Vijayanagar bus stand கிட்ட.", "It is near Adyar signal.").
- **L34 again:** 8 of 8 outbox rows `PENDING`, 0 attempts. Audit log: only consent (12) and safety (1).
- **Interruption works when the client handles it.** Voice interruption in the tester fired 6 times (calls 07 and 10) and cut 4.1–8.2 s of remaining agent audio each time, which shows how much the agent over-talks (L30).
- **Pace preference:** during calls 07–08 the owner raised read-back pace to 1.4× before settling at 1.1×. Even 1.1× felt slow for read-backs; shorter text matters more than speed.

### All 10 calls: outcome
| Measure | Result |
|---|---|
| Calls sealed | 7 of 10 (not sealed: 06 died after a P0 barge-in, 08 read-back loop, 09 noise) |
| **Calls that produced a fully correct complaint** (right issue, the caller's own place words, right office, issue text = complaint) | **0 of 10** |
| Calls with Tamil-only speech | 0 of 10 (office names in English every time) |
| Calls the agent ended properly | 0 of 10 by the build (2 by the harness goodbye) |
| Voice cases dispatched | 0 of 8 |
| End of speech → you hear it (browser-measured, 33 turns) | median 1,327 ms, p90 1,698, max 2,279 |
| End of speech → first audio sent (server, 76 turns) | median 1,295 ms, p90 1,588, max 2,278 |
| STT / TTS first chunk | 638 / 632 ms median; STT p90 854 (noisy call up to 1,145) |

**What "90% gold" should mean for build 5** (proposed acceptance for the next live run, same 10 scenarios):
- ≥9 of 10 calls produce a fully correct complaint and end with a goodbye.
- 0 English words in Tamil speech.
- 0 made-up streets.
- Browser-measured median ≤1,200 ms.
- Voice interruption works on every reply.
- Every sealed case is dispatched or handed off honestly.

### Harness changes for calls 7+ (marked, not build fixes)
- Pace is adjustable live (`/harness/pace`). Default for the next calls: read-back 0.95, normal 1.1.
- The speech-to-text buffer is capped at the most recent 28 s, so L18 doesn't end calls.
- After a sealed case, "நன்றி" or "bye" gets a harness goodbye and the tester hangs up (L12 remains a build defect).
- Tester: a new reply stops the old audio; you can interrupt by speaking (in the browser, with headphones).

## Calls
| Call | Scenario | Result |
|---|---|---|
| 1 (`studio-live-1`) | Chennai Tanglish happy path | Static audio (L1); made-up street (L9); correction ignored (L10); sealed by "சரி சரி" (L11); no ending (L12); never dispatched (L15) |
| call-01 | Chennai happy path | Ward 103 ✔; "Vth Ave" made up; "ஆமா" counted as seal 1; "நன்றி / Bye" ×5 all got the completion line |
| call-02 | Anna Nagar disambiguation | Tamil question offering Ward 102 or 103 ✔; "Anna Arch · IIIrd Ave" made up; channel became `gcc_email_or_whatsapp` (no config) |
| call-03 | Madurai | Sent to the Adyar office (E1, live); protests ignored (L25); "முறுதி" ×4 rejected (L20); sealed by "சரி" |
| call-04 | Coimbatore, Kongu | Sewage filed as drinking water and sent to CMWSSB (L22); made-up street (L23); "ஆமாங்க" not recognised (L21) |
| call-05 | Tirunelveli | Raw sentence stored as the address, then Palayamkottai lost (L24); CMWSSB (L22); "too slow" (L19); Gujarati-script transcript (L27) |
| call-06 | P0 live wire | Hazard caught in 1.1 s ✔; 21.9 s message (L19); barge-in committed, then the over-30 s speech-to-text request killed the call (L18) |
| call-07 | Correction mid-call | Tamil-script "வேலச்சேரி" not matched (L39); correction → Ward 178 ✔; channel without a config; issue text = the correction (L32); sealed by "சரி" + "உறுதி"; harness goodbye ✔ |
| call-08 | Interruption | Long description cut off (L40); made-up pothole (L41); identical read-back 8×, "நிறுத்துங்க" ignored (L42); not sealed |
| call-09 | No headphones, noise | Never started: generic "couldn't hear" ×5, human offer can't be accepted (L45); Gujarati "હા." (L43). Partly harness |
| call-10 | English + digits | English misheard twice (L44); garbled place stored raw (L24); Adyar ✔; phone grouped ✔ but stored in clear (E6); two questions in one turn (L46); Devanagari/Gujarati transcripts (L43); harness goodbye ✔ |
