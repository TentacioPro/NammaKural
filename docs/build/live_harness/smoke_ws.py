import asyncio, base64, json, os, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from pathlib import Path
import httpx, websockets

for line in Path(os.environ.get("NK_ENV_FILE", "D:/NammaKural/.env")).read_text(encoding="utf-8").splitlines():
    if line.startswith("SARVAM_API_KEY="):
        KEY = line.split("=", 1)[1].strip().strip('"')

RX = []
TEXT = "டவர் பார்க் பக்கத்துல ஸ்ட்ரீட் லைட் எரியல, ரெண்டு நாளா"


async def main():
    r = httpx.post("https://api.sarvam.ai/text-to-speech", headers={"api-subscription-key": KEY},
                   json={"text": TEXT, "target_language_code": "ta-IN", "model": "bulbul:v3", "speaker": "kavitha",
                         "speech_sample_rate": 16000}, timeout=30)
    print("tts status", r.status_code, r.text[:200] if r.status_code != 200 else "")
    wav = base64.b64decode(r.json()["audios"][0])
    pcm = wav[44:]
    sid = "smoke-synthetic-1"
    httpx.post(f"http://127.0.0.1:8795/v1/sessions/{sid}/consent", json={"granted": True})
    async with websockets.connect(f"ws://127.0.0.1:8795/ws/voice/{sid}", max_size=None) as ws:
        print("init", json.loads(await ws.recv())["type"])
        step = 4096
        chunks = [pcm[i:i + step] for i in range(0, len(pcm), step)] + [b"\x00" * step] * 12
        for i, c in enumerate(chunks):
            await ws.send(json.dumps({"type": "user_audio_chunk", "pcm_b64": base64.b64encode(c).decode(), "rate_hz": 16000,
                                      "ch": 1, "seq": i + 1, "force_eot": i == len(chunks) - 1}))
            await asyncio.sleep(0.128)
        t_end = time.time()
        got_audio = 0
        try:
            while True:
                m = json.loads(await asyncio.wait_for(ws.recv(), timeout=15))
                if m["type"] == "user_transcript":
                    print("transcript:", m["text"], f"+{time.time()-t_end:.2f}s")
                elif m["type"] == "agent_response":
                    p = m["payload"]
                    print("agent:", p["tts_text"], "| slots:", p["filled_slots"].get("ward"), p["filled_slots"].get("category"))
                elif m["type"] == "audio":
                    got_audio += 1; RX.append(base64.b64decode(m["audio_base_64"]))
                    if got_audio == 1:
                        print(f"first audio +{time.time()-t_end:.2f}s")
                elif m["type"] == "interruption":
                    print("interruption", m)
        except asyncio.TimeoutError:
            print("audio chunks:", got_audio); import numpy as np; a=np.frombuffer(b"".join(RX),dtype=np.int16).astype(float); print("rx seconds", len(a)/16000, "zcr", round(float(np.mean(np.abs(np.diff(np.sign(a)))>0)),3), "rms", round(float(np.sqrt(np.mean(a**2))),1))

asyncio.run(main())
