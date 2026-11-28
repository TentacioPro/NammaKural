"""Add acceptance criteria to C66-C79 and live-evidence criteria to concepts that failed in build 4 live calls."""
import json
from pathlib import Path

P = Path("D:/NammaKural/docs/build/CONCEPTS.json")
d = json.loads(P.read_text(encoding="utf-8"))

NEW = {
    "C66": [
        "A sealed case from /ws/voice (not only HTTP /turn) creates exactly one outbox row that is processed by a separate worker, with retries and a dead-letter queue",
        "The case reaches the channel chosen for that case (its own channel_id), never a process-wide default channel",
        "Citizen notification text states the true outcome: handoff ready, sent with receipt, or failed — never 'queued at the department' without a receipt",
    ],
    "C67": [
        "Generic nouns (bus stand, market, temple, school) never resolve a jurisdiction; a district named in the utterance always outranks a fixture alias",
        "The citizen's own place words are kept verbatim in location_address; a gazetteer street or ward is never appended unless the citizen said it",
        "Outside fixture coverage, ward and zone stay empty (abstain) and the district-level body is used; a jurisdiction outside the resolved district counts as confidently wrong in the gate",
    ],
    "C68": [
        "Sewage/drainage, drinking water, streetlight, garbage and road issues map to distinct categories in Tamil, Tanglish and dialect phrasing (e.g. 'சாக்கடை தண்ணி road-ல ஓடுது' is drainage, not water supply)",
        "The department is chosen per local-body type and district: CMWSSB only inside Chennai; TWAD or the local body elsewhere",
        "Each category has a Tamil spoken name and a formal petition name; agency names in tts_text are Tamil",
    ],
    "C69": [
        "Each channel config declares delivery_mode, receipt support, rate limit and required fields; a case cannot be dispatched to a channel id that has no config",
        "Sandbox modes never mark a case VERIFIED or submitted=True; only a real receipt does",
        "A channel adapter returns a parsed receipt or a typed failure; failures go to retry or DLQ with the reason",
    ],
    "C70": [
        "The mandate is asked as an explicit opt-in (unticked by default) separate from data-processing consent",
        "The mandate record (time, wording, revision) is stored with the case and attached to every outbound submission",
        "Withdrawing the mandate before dispatch stops dispatch; after dispatch it is recorded and shown to the operator",
    ],
    "C71": [
        "Operators see a queue of sealed cases with route, confidence, mandate and evidence, and can approve, re-route or reject with a reason",
        "Every operator action is audited with actor and before/after values",
        "SLA timers per case are visible and sortable",
    ],
    "C72": [
        "Receipts or ticket numbers from a channel are ingested and linked to the case",
        "SLA breach triggers escalation (e.g. CM Cell 1100) with the citizen informed",
        "The citizen receives status updates by SMS or WhatsApp in Tamil",
    ],
    "C73": [
        "Cases with the same issue, ward and nearby place within a window form one cluster with a supporter count",
        "Clustering is advisory: it never blocks a citizen's own filing",
        "Cross-district matches never cluster",
    ],
    "C74": [
        "A PSTN call (8 kHz) reaches the same orchestrator with explicit resampling and a separate latency budget",
        "Barge-in and end-of-turn work on 8 kHz audio in replay tests",
        "The agent can end the call (hang up) after a goodbye",
    ],
    "C75": [
        "Live or replayed Kongu, Madurai, Nellai and Chennai utterances fill issue, place and duration correctly (e.g. 'ஆமாங்க' is yes, 'நேற்றுலேருந்து' is a duration)",
        "Speech-to-text output in a non-Tamil, non-Latin script (e.g. Gujarati) is rejected and re-asked, not used",
        "Border-district languages are detected and routed to a fallback (human or text) rather than misparsed",
    ],
    "C76": [
        "Cached synthetic Tamil WAVs per persona are replayed through /ws/voice with real ASR and TTS and scored against PRODUCT thresholds",
        "The simulator includes interruption, correction, silence and noise personas",
        "Without a provider key the release gate reports skipped and not passed",
    ],
    "C77": [
        "An operator can flag a turn; the flagged turn becomes a golden case with expected outcome",
        "The next build must pass every promoted case",
        "Each finding in the live-trace audit has a promoted golden case",
    ],
    "C78": [
        "Per-number and per-session rate limits; abusive or spam calls are ended politely",
        "Cost per call is recorded (STT seconds sent, TTS characters) and STT audio is trimmed to speech",
        "Per-provider budgets and alerts",
    ],
    "C79": [
        "Retention windows per data type; raw audio is not stored by default",
        "Stored transcripts and agent text are PII-redacted, including read-back phone numbers",
        "An immutable audit log records every outbound submission",
    ],
}

LIVE = {  # extra criteria from build 4 live calls (docs/audit/open-voice-drafter-build4-live-trace.md)
    "C8": "Live: speaking over the agent stops playback within 300 ms on normal replies, not only on the P0 path (L17)",
    "C9": "Live: the end-of-turn hangover never drops below 600 ms for free text or addresses during a call (L4)",
    "C12": "Live: the server holds a SPEAKING state until the client reports playback finished (L5)",
    "C17": "Live: speech-to-text calls are non-blocking and each session has its own audio buffer (L6)",
    "C18": "Live: the audio sent to speech-to-text is the speech segment only, never more than 30 s (L3, L18)",
    "C21": "Live: 'முறுதி' and 'முருதி' are repaired to 'உறுதி' for the seal (L20)",
    "C22": "Live: trailing silence after a reply never triggers a speech-to-text request; near-silence hallucinations ('For the.') are rejected (L7, L27)",
    "C24": "Live: '2 நாளா', '3 நாள் ஆச்சு' and 'நேற்றுலேருந்து' fill duration; phone digits never do (L26, E7)",
    "C26": "Live: closing words after sealing end the call with a goodbye; there is an end-call action (L12)",
    "C28": "Live: a protest about the read-back ('நான் Madurai-ன்னு சொல்லிக்கிட்டு இருக்கேன்', 'தப்பா பேசுறீங்க') starts a repair that asks which part is wrong (L25)",
    "C29": "Live: greetings and mic checks ('Hello, கேக்குதா?') get a short answer, not a failed-complaint reply (L13)",
    "C31": "Live: the same read-back is never spoken more than twice in a row (L25)",
    "C44": "Live: read-backs are short (issue, place, since when, 'சரியா?') and under 8 s of audio (L14, L30)",
    "C48": "Live: the browser hears speech, not static: the TTS codec matches what the client decodes (L1); each reply is synthesised once (L2)",
    "C49": "Live: 0.75x pace is used only for digits (phone, OTP), never for whole read-backs or the P0 message (L19, L29)",
    "C52": "Live: after the P0 instruction, the agent asks where the hazard is and the message is under 8 s (L28)",
    "C56": "Live: 'சரி', 'aama' and other yes-words never count toward the seal; only the seal keywords do (E2, L11)",
}

for c in d["concepts"]:
    if c["id"] in NEW and not c["acceptance"]:
        c["acceptance"] = NEW[c["id"]]
    if c["id"] in LIVE and LIVE[c["id"]] not in c["acceptance"]:
        c["acceptance"].append(LIVE[c["id"]])

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("criteria now:", sum(len(c["acceptance"]) for c in d["concepts"]),
      "| empty:", [c["id"] for c in d["concepts"] if not c["acceptance"]])
