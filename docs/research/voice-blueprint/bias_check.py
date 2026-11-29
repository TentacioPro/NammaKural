"""Count vendor, number, Tamil and civic wording in the old 79 concepts. Run: python -I bias_check.py"""
import json, re
from pathlib import Path
d = json.loads((Path(__file__).resolve().parents[2] / "build/CONCEPTS.json").read_text(encoding="utf-8"))["concepts"]
CHECKS = {
    "vendor": r"LiveKit|Silero|Coturn|Sarvam|saaras|Gemma|PostgreSQL|PostGIS|Prometheus|IndicConformer|Vaani|IISc|OTel|GCC|PGRS",
    "number": r"\d+\s*(ms|s\b|kHz|dBFS|x|MB|%)|\d\.\d+x|>\s*\d",
    "tamil": r"Tamil|Tanglish|தமிழ்|Kodunthamizh|நீங்க|ம்ம்|நிறுத்து|உறுதி|niruthunga|IST",
    "civic": r"Civic|DPDP|Aadhaar|UIDAI|OTP|Officer|Petition|Ward|Agency|jurisdiction|department|citizen|mandate|grievance|case|Statewide|back-office|clustering|channel",
}
for name, rx in CHECKS.items():
    ids = [c["id"] for c in d if re.search(rx, c["title"] + " " + c["summary"], re.I)]
    print(f"{name}: {len(ids)} {ids}")
