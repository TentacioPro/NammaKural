# READ-ONLY REFERENCE extracted from a prior build. Port the behavior; never import this file.
# Imports and helpers it relied on are intentionally omitted.

IST = ZoneInfo("Asia/Kolkata")


TAMIL_DIGITS = {
    "பூஜ்ஜியம்": 0, "சுழியம்": 0, "ஒன்று": 1, "ரெண்டு": 2, "இரண்டு": 2,
    "மூணு": 3, "மூன்று": 3, "நாலு": 4, "நான்கு": 4, "அஞ்சு": 5, "ஐந்து": 5,
    "ஆறு": 6, "ஏழு": 7, "எட்டு": 8, "ஒன்பது": 9, "ஒம்பது": 9, "பத்து": 10,
    "இருபது": 20, "முப்பது": 30, "நாற்பது": 40, "ஐம்பது": 50,
    "நூறு": 100, "ஆயிரம்": 1000,
}


_ORDINALS = {"முதலாவது": 1, "இரண்டாவது": 2, "மூணாவது": 3, "மூன்றாவது": 3,
             "நாலாவது": 4, "நான்காவது": 4, "ஐந்தாவது": 5, "அஞ்சாவது": 5}


_RELATIVE_DAYS = {
    "இன்னைக்கு": 0, "இன்று": 0, "நாளைக்கு": 1, "நாளை": 1,
    "நேத்து": -1, "நேற்று": -1, "முன்னாடி": None, "முன்பு": None,
}


_PARTS_OF_DAY = {"காலை": 8, "மதியம்": 13, "மாலை": 18, "இரவு": 21}


REPAIR_DENYLIST = {
    "இல்ல", "இல்லை", "வேண்டாம்", "ஆமா", "ஆமாங்க", "சரி", "உறுதி", "confirm",
    "நான்", "என்", "என்னோட",
}


def parse_tamil_numbers(text: str) -> str:
    """Spoken Tamil digit sequences -> normalized digits (#24)."""
    tokens = text.split()
    out: list[str] = []
    i = 0
    while i < len(tokens):
        t = tokens[i].strip(".,!?")
        if t in _ORDINALS:
            out.append(str(_ORDINALS[t]) + "வது")
            i += 1
            continue
        if t in TAMIL_DIGITS and TAMIL_DIGITS[t] < 10 and any(
                x.strip(".,!?") in TAMIL_DIGITS and TAMIL_DIGITS[x.strip(".,!?")] < 10
                for x in tokens[i + 1:i + 12]):
            digits = []
            j = i
            while j < len(tokens):
                tt = tokens[j].strip(".,!?")
                if tt in TAMIL_DIGITS and TAMIL_DIGITS[tt] < 10:
                    digits.append(str(TAMIL_DIGITS[tt])); j += 1
                else:
                    break
            out.append("".join(digits)); i = j; continue
        if t in TAMIL_DIGITS:
            out.append(str(TAMIL_DIGITS[t])); i += 1; continue
        out.append(tokens[i]); i += 1
    return " ".join(out)


def parse_relative_date(text: str, now: datetime | None = None) -> datetime | None:
    """Resolve relative day phrases strictly in IST (#24)."""
    now = now or datetime.now(IST)
    for phrase, offset in _RELATIVE_DAYS.items():
        if phrase in text:
            if offset is None:
                m = re.search(r"(\d+)\s*(?:நாள்|days?)\s*" + re.escape(phrase), text)
                if m:
                    return now + timedelta(days=-int(m.group(1)))
                return None
            day = (now + timedelta(days=offset)).date()
            hour = 12
            for part, h in _PARTS_OF_DAY.items():
                if part in text:
                    hour = h
                    break
            return datetime(day.year, day.month, day.day, hour, tzinfo=IST)
    m = re.search(r"(\d+)\s*(?:நாளா|நாட்களா|days?)", text)
    if m:
        return now - timedelta(days=int(m.group(1)))
    return None
