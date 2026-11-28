# READ-ONLY REFERENCE extracted from a prior build. Port the behavior; never import this file.
# Imports and helpers it relied on are intentionally omitted.

_BACKCHANNEL_SET = {
    "ok",
    "okay",
    "mm-hmm",
    "mhm",
    "hmm",
    "seri",
    "aama",
    "aa",
    "right",
    "yes",
    "yep",
    "yeah",
    "got it",
    "sari",
    "சரி",
    "ஆமா",
}


_INTERRUPT_RE = re.compile(
    r"\b(stop|wait|hold on|pause|excuse me|niruthunga|nillunga|maathu|change)\b|நிறுத்து",
    re.IGNORECASE,
)


_EMERGENCY_ROUTES = (
    (r"\b(?:1906|(?:lpg |cooking )?gas leak(?:ing)?|gas kasivu)\b|எரிவாயு கசிவு|கேஸ் கசிவு", "1906"),
    (r"\b(?:101|fire|on fire|thee pidich\w*)\b|தீப்பிடி|தீ பிடி|தீ விபத்து", "101"),
    (r"\b(?:108|ambulance|heart attack|unconscious)\b|ஆம்புலன்ஸ்|மயங்கி|மாரடைப்பு", "108"),
    (r"\b(?:112|electrocut(?:ed|ion|ing)|life.threatening)\b|மின்சாரம் தாக்கி|உயிருக்கு ஆபத்து", "112"),
)


def life_safety_helpline(text: str) -> str | None:
    numbers = [number for pattern, number in _EMERGENCY_ROUTES if re.search(pattern, text, re.IGNORECASE)]
    return "112" if len(numbers) > 1 else next(iter(numbers), None)


def classify_semantic_vad(transcript: str, assistant_speaking: bool = False) -> dict[str, Any]:
    """Distinguish backchannels & street bystander chatter from real interruption turns."""
    cleaned = re.sub(r"[^\w\s\u0B80-\u0BFF-]", "", transcript.strip().lower())
    words = [w for w in cleaned.split() if w]
    if _INTERRUPT_RE.search(cleaned):
        return {
            "action": "interrupt",
            "reason": "explicit_stop_cue",
            "truncate_audio": True,
        }
    if assistant_speaking and not life_safety_helpline(cleaned) and not resolve_explicit_place(cleaned) and (
        cleaned in _BACKCHANNEL_SET or len(words) < 3 or all(word in _BACKCHANNEL_SET for word in words)
    ):
        return {
            "action": "not_turn",
            "reason": "backchannel_or_short_bystander_noise",
            "truncate_audio": False,
        }
    return {
        "action": "process_turn",
        "reason": "complete_citizen_utterance",
        "truncate_audio": assistant_speaking,
    }


_ISSUE_PATTERNS = {
    "garbage_1100": r"\b(?:garbage|kuppai|close[ds]?|20491|1100)\b|குப்பை|மூடிட்டாங்க",
    "ration_tnpds": r"\b(?:ration|arisi|fingerprint|tnpds)\b|ரே[ஷச]ன்|விரல்ரேகை",
    "sewage_pothole": r"\b(?:sewage|sa+kka?dai|sa?kaadai|sakadai|potholes?|drainage)\b|சாக்கட|போ[த்]*தோல்|பாட்ஹோல்",
    "road_flooding": r"\b(?:water[ -]?logg(?:ing|ed)|street flooding|road flooding)\b|(?:\broads?\b|\bstreets?\b|சாலை|தெரு).{0,55}(?:\b(?:flood(?:ed|ing)?|standing water|under water|water (?:stagnation|accumulation))\b|தண்ண(?:ி|ீர்).{0,20}(?:நிரம்ப|தேங்))|(?:மழைத்?\s*தண்ணீர்|மழைநீர்).{0,20}தேங்",
    "water_pipe": r"\b(?:kudineer|water|pipes?|tha+nni|thanniir)\b|குடிநீர்|தண்ண[ீி]|தண்ணி|வாட்ட[ர்]+|பை[ப்]+|குழாய்",
    "streetlight_eb": r"\b(?:street\s*lights?|lights?|eriyal[ae]?|wire|transformer|spark|current|karant|kambam|theru\s*vilakku)\b|தெரு\s*விளக்கு|லை[ட்]+|கரண்[ட்]+|மின்\s*கம்பி|எரியல|பொடல|தீப்பொறி",
}


_ROAD_DEFECT = re.compile(r"(?:ரோட|சாலை|\broad\b).{0,20}(?:குழி|உடை|மோசம்|gundu|kuzhi|damag)")


_VICINITY = re.compile(
    r"(?P<before>[^,;.!?]+?)(?:\s+(?:பக்கத்துல|பக்கத்தில்|அருகில்|எதிரில்|ஆப்[போ]+சிட்\S*|"
    r"pakkathula|pakkam|arugil|opposite-la)(?:\s|$)|\s+(?:இருக்கேன்|இருக்கேனுங்க)(?:\s|$))|"
    r"\b(?:near|opposite|by)\s+(?P<after>[^,;.!?]+)", re.I,
)


_PLACE_WORD = re.compile(
    r"\b(?:mall|junction|market|school|temple|bridge|station|park|street|road|avenue|bus stand|company|office)\b|"
    r"மால்|சந்தை|பள்ளி|கோவில்|பாலம்|நிலையம்|மார்க்கெட்|பார்க்|தெரு|நகர்|சந்திப்பு",
    re.I,
)
