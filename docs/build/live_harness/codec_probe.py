import sys, io, httpx
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
for line in Path(__import__("os").environ.get("NK_ENV_FILE", "D:/NammaKural/.env")).read_text(encoding="utf-8").splitlines():
    if line.startswith("SARVAM_API_KEY="):
        KEY = line.split("=", 1)[1].strip().strip('"')
for codec in ["linear16", "pcm", "wav", "mp3"]:
    body = {"text": "வணக்கம், சொல்லுங்க.", "target_language_code": "ta-IN", "speaker": "kavitha", "pace": 1.0,
            "speech_sample_rate": 16000, "model": "bulbul:v3", "output_audio_codec": codec}
    with httpx.stream("POST", "https://api.sarvam.ai/text-to-speech/stream", headers={"api-subscription-key": KEY}, json=body, timeout=20) as r:
        data = r.read()
        print(codec, r.status_code, r.headers.get("content-type"), len(data), data[:12], data[:200] if r.status_code != 200 else "")
