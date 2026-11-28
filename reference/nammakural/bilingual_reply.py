# READ-ONLY REFERENCE extracted from a prior build. Port the behavior; never import this file.
# Imports and helpers it relied on are intentionally omitted.

_CORRECTION = re.compile(r"^\s*(?:\b(?:illa|change|actually|instead|no)\b|மாற்று|இல்ல)", re.I)


_PROBLEM_DAYS = re.compile(r"(?<!\d)(\d{1,3})\s*(?:-\s*)?(?:days?\b|naa?l\w*\b|நாள|நாட்கள)", re.I)


_PUBLIC_STREETLIGHT = re.compile(r"street\s*light|street[ -]lamp|தெரு\s*விளக்கு|ஸ்ட்ரீட்\s*லைட்", re.I)


_RESUME_REQUEST = re.compile(r"^(?:continue|go on|repeat(?: that)?|wait|hold on|சொல்லுங்க|தொடருங்க|மீண்டும் சொல்லுங்க|இருங்க)[\s.!?,]*$", re.I)


_END_CALL = re.compile(r"^(?:please )?(?:end (?:the )?call|hang up|cut the call|அழைப்பை முடிங்க|கால் கட் பண்ணுங்க)[\s.!?,]*$", re.I)


def split_tts_clauses(reply: str) -> list[str]:
    """Break final reply into short speech synthesis clauses for low-TTFA streaming playback."""
    parts = [p.strip() for p in re.split(r"(?<=[.!?,।])\s+", reply.strip()) if p.strip()]
    return parts or ([reply.strip()] if reply.strip() else [])


def _parse_bilingual_json(raw: str) -> tuple[str, str | None]:
    """Parse optional {"display_text", "tts_text"} JSON from fast LLM turn."""
    cleaned = re.sub(r"```(?:json)?|```", "", raw).strip()
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start != -1 and end > start:
        try:
            obj = json.loads(cleaned[start : end + 1])
            if isinstance(obj, dict) and obj.get("display_text"):
                disp = str(obj["display_text"]).strip()
                tts = str(obj.get("tts_text") or "").strip() or None
                return disp, tts
        except json.JSONDecodeError:
            pass
    return cleaned, None


def speech_fields(display: str, spoken: str) -> dict[str, Any]:
    """Keep display compatibility and synthesize only Tamil-script speech and numbers."""
    return {
        "reply": display,
        "display_text": display,
        "tts_text": spoken,
        "clauses": split_tts_clauses(spoken),
    }


def _tamil_prompt(state: str, analysis: dict[str, Any], cooldown: dict[str, Any] | None) -> str:
    if cooldown and not cooldown["override_allowed"]:
        return "இந்தப் புகார் ஏற்கனவே இருக்கு. மேல் உதவிக்கு 1100 எண்ணை அழையுங்க."
    if state == "DISAMBIGUATE":
        area = analysis.get("ambiguous_area")
        if area == "velachery":
            return "விஜயநகர் பேருந்து நிலையம் பக்கமா, பீனிக்ஸ் மால் பக்கமா?"
        if area == "anna_nagar":
            return "டவர் பார்க் பக்கமா, அண்ணா ஆர்ச் பக்கமா?"
        if analysis.get("has_place") and not analysis["landmark"].get("ward"):
            return "இடத்தை குறிச்சுக்கிட்டேன். வார்டை சரிபார்க்க அருகிலுள்ள சந்திப்பு பெயரை சொல்லுங்க அல்லது ஜிபிஎஸ் அனுமதிங்க."
        if not analysis.get("has_place"):
            return "பிரச்சனை புரிஞ்சுது. பக்கத்துல இருக்கிற அடையாளம் அல்லது தெருப் பேரை சொல்லுங்க."
        return "இடத்தை குறிச்சுக்கிட்டேன். அங்க என்ன பிரச்சனைன்னு சொல்லுங்க."
    if state == "HITL_SEAL":
        ward = re.sub(r"[^0-9]", "", analysis["landmark"]["ward"])
        prefix = f"வார்டு {ward} கிடைச்சிருக்கு. " if ward else ""
        warning = "மின் ஆபத்துக்கு 1912 எண்ணை அழையுங்க. " if analysis["urgency"]["tier"] == "CRITICAL_SAFETY" else ""
        return warning + prefix + "ஒருமுறை கடவுச்சொல்லை சரிபார்த்துட்டு, தனித்தனி முறையா உறுதின்னு சொல்லுங்க."
    return "என்ன உதவி அல்லது புகார் சொல்ல விரும்புறீங்க? எந்த இடம்னு சொல்லுங்க."
