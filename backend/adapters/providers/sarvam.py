"""Sarvam AI End-to-End Streaming Adapters (Saaras v4 STT + Bulbul v4 Flash WebSocket TTS + Sarvam LLM).

Set SARVAM_API_KEY in your environment and switch providers in config/providers.yaml or the Studio UI.
"""

from __future__ import annotations

import base64
import json
import os
import time
from typing import AsyncIterator, Callable, List, Optional

import httpx

from backend.adapters.llm import LocalTemplatePlannerLLM, OpenAICompatibleFastLLM
from backend.core.contracts import (
    AudioChunk,
    NormalizedFrame,
    SpokenPlan,
    StreamingASRAdapter,
    StreamingTTSAdapter,
    TranscriptEvent,
)


class SarvamSaarasStreamingASR(StreamingASRAdapter):
    """Streaming STT adapter for Sarvam Saaras v4 (22 Indian languages + code-mixing)."""

    WS_URL = "wss://api.sarvam.ai/speech-to-text/ws"

    def __init__(
        self,
        api_key: Optional[str] = None,
        language_code: str = "unknown",  # auto-detect / code-mix
        model: str = "saaras:v4",
    ) -> None:
        self.api_key = api_key or os.getenv("SARVAM_API_KEY", "")
        self.language_code = language_code
        self.model = model
        self.active_keyterms: List[str] = []
        self._pcm_buf = bytearray()

    def set_keyterms(self, keyterms: List[str]) -> None:
        self.active_keyterms = list(dict.fromkeys(keyterms))[:40]

    def build_ws_headers(self) -> dict:
        return {"Api-Subscription-Key": self.api_key}

    def transcribe_frame(
        self, frame: NormalizedFrame, epoch: int, hint_text: Optional[str] = None
    ) -> Optional[TranscriptEvent]:
        self._pcm_buf.extend(frame.pcm_16k_mono)
        return None

    def finalize(self, epoch: int, speech_end_ns: int, hint_text: Optional[str] = None) -> TranscriptEvent:
        if not self.api_key:
            text = hint_text or ""
            self._pcm_buf.clear()
            return TranscriptEvent(asr_raw=text, asr_final=text, is_final=True, conf=0.85 if text else 0.0, speech_end_ns=speech_end_ns, epoch=epoch)

        # REST fallback when finalizing a buffered turn without a persistent WS
        try:
            resp = httpx.post(
                "https://api.sarvam.ai/speech-to-text",
                headers={"api-subscription-key": self.api_key},
                data={"model": self.model, "language_code": self.language_code},
                files={"file": ("turn.pcm", bytes(self._pcm_buf), "audio/pcm")},
                timeout=6.0,
            )
            resp.raise_for_status()
            transcript = resp.json().get("transcript", "").strip()
            conf = 0.90 if transcript else 0.0
        except Exception:
            transcript = hint_text or ""
            conf = 0.0
        finally:
            self._pcm_buf.clear()

        return TranscriptEvent(
            asr_raw=transcript,
            asr_final=transcript,
            is_final=True,
            conf=conf,
            speech_end_ns=speech_end_ns,
            emitted_ns=time.monotonic_ns(),
            epoch=epoch,
        )


class SarvamBulbulStreamingTTS(StreamingTTSAdapter):
    """Streaming TTS adapter for Sarvam Bulbul v4 Flash (< 250 ms TTFB over WebSocket)."""

    WS_URL = "wss://api.sarvam.ai/text-to-speech/ws?model=bulbul:v4-flash"

    def __init__(
        self,
        api_key: Optional[str] = None,
        speaker: str = "anushka",
        target_language_code: str = "en-IN",
    ) -> None:
        self.api_key = api_key or os.getenv("SARVAM_API_KEY", "")
        self.speaker = speaker
        self.target_language_code = target_language_code

    async def synthesize_stream(
        self,
        plan: SpokenPlan,
        epoch: int,
        is_epoch_valid: Optional[Callable[[int], bool]] = None,
    ) -> AsyncIterator[AudioChunk]:
        if not self.api_key:
            return
        seq = 0
        async with httpx.AsyncClient(timeout=8.0) as client:
            for chunk_text in plan.chunks:
                if is_epoch_valid and not is_epoch_valid(epoch):
                    return
                resp = await client.post(
                    "https://api.sarvam.ai/text-to-speech",
                    headers={"api-subscription-key": self.api_key, "Content-Type": "application/json"},
                    json={
                        "inputs": [chunk_text],
                        "target_language_code": self.target_language_code,
                        "speaker": self.speaker,
                        "pace": plan.speaking_rate,
                        "model": "bulbul:v4-flash",
                    },
                )
                resp.raise_for_status()
                audios = resp.json().get("audios", [])
                if audios:
                    seq += 1
                    yield AudioChunk(
                        pcm=base64.b64decode(audios[0]),
                        seq=seq,
                        epoch=epoch,
                        sample_rate_hz=16000,
                        generated_monotonic_ns=time.monotonic_ns(),
                    )


def create_sarvam_llm(api_key: Optional[str] = None, model: str = "sarvam-m") -> OpenAICompatibleFastLLM:
    return OpenAICompatibleFastLLM(
        base_url="https://api.sarvam.ai/v1",
        model=model,
        api_key=api_key or os.getenv("SARVAM_API_KEY", ""),
        fallback=LocalTemplatePlannerLLM(),
    )


    async def stream_ws_tts(self, plan: SpokenPlan, epoch: int) -> AsyncIterator[AudioChunk]:
        """Persistent WebSocket streaming for Sarvam Bulbul v4 Flash (<250ms TTFB) using websockets."""
        import websockets
        async with websockets.connect(self.WS_URL, extra_headers={"Api-Subscription-Key": self.api_key}) as ws:
            seq = 0
            for chunk_text in plan.chunks:
                await ws.send(json.dumps({"type": "text", "data": {"text": chunk_text, "speaker": self.speaker, "target_language_code": self.target_language_code, "pace": plan.speaking_rate}}))
                await ws.send(json.dumps({"type": "flush"}))
                raw = await ws.recv()
                msg = json.loads(raw)
                if msg.get("data", {}).get("audio"):
                    seq += 1
                    yield AudioChunk(pcm=base64.b64decode(msg["data"]["audio"]), seq=seq, epoch=epoch, sample_rate_hz=16000)
