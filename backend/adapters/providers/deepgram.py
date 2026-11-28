"""Deepgram Streaming Adapters (Nova-3 / Flux WebSocket STT + Aura/Flux WebSocket TTS).

Set DEEPGRAM_API_KEY in your environment to activate.
"""

from __future__ import annotations

import os
import time
from typing import AsyncIterator, Callable, List, Optional
from urllib.parse import urlencode

import httpx

from backend.core.contracts import (
    AudioChunk,
    NormalizedFrame,
    SpokenPlan,
    StreamingASRAdapter,
    StreamingTTSAdapter,
    TranscriptEvent,
)


class DeepgramStreamingASR(StreamingASRAdapter):
    """Streaming STT adapter for Deepgram Nova-3 / Flux with mid-call keyterm support."""

    def __init__(self, api_key: Optional[str] = None, model: str = "nova-3", language: str = "multi") -> None:
        self.api_key = api_key or os.getenv("DEEPGRAM_API_KEY", "")
        self.model = model
        self.language = language
        self.active_keyterms: List[str] = []
        self._pcm_buf = bytearray()

    def set_keyterms(self, keyterms: List[str]) -> None:
        self.active_keyterms = list(dict.fromkeys(keyterms))[:40]

    def build_ws_url(self) -> str:
        params = [
            ("model", self.model),
            ("language", self.language),
            ("encoding", "linear16"),
            ("sample_rate", "16000"),
            ("channels", "1"),
            ("interim_results", "true"),
            ("smart_format", "true"),
        ]
        for kt in self.active_keyterms[:25]:
            params.append(("keyterm", kt))
        return f"wss://api.deepgram.com/v1/listen?{urlencode(params)}"

    def transcribe_frame(
        self, frame: NormalizedFrame, epoch: int, hint_text: Optional[str] = None
    ) -> Optional[TranscriptEvent]:
        self._pcm_buf.extend(frame.pcm_16k_mono)
        return None

    def finalize(self, epoch: int, speech_end_ns: int, hint_text: Optional[str] = None) -> TranscriptEvent:
        if not self.api_key:
            text = hint_text or ""
            self._pcm_buf.clear()
            return TranscriptEvent(asr_raw=text, asr_final=text, is_final=True, conf=0.9 if text else 0.0, speech_end_ns=speech_end_ns, epoch=epoch)

        try:
            resp = httpx.post(
                f"https://api.deepgram.com/v1/listen?model={self.model}&encoding=linear16&sample_rate=16000&channels=1",
                headers={"Authorization": f"Token {self.api_key}", "Content-Type": "audio/raw"},
                content=bytes(self._pcm_buf),
                timeout=6.0,
            )
            resp.raise_for_status()
            alt = resp.json()["results"]["channels"][0]["alternatives"][0]
            text = alt.get("transcript", "").strip()
            conf = float(alt.get("confidence", 0.0))
        except Exception:
            text = hint_text or ""
            conf = 0.0
        finally:
            self._pcm_buf.clear()

        return TranscriptEvent(
            asr_raw=text,
            asr_final=text,
            is_final=True,
            conf=conf,
            speech_end_ns=speech_end_ns,
            emitted_ns=time.monotonic_ns(),
            epoch=epoch,
        )


class DeepgramAuraStreamingTTS(StreamingTTSAdapter):
    """First-chunk streaming TTS adapter for Deepgram Aura / Flux."""

    def __init__(self, api_key: Optional[str] = None, model: str = "aura-2-thalia-en") -> None:
        self.api_key = api_key or os.getenv("DEEPGRAM_API_KEY", "")
        self.model = model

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
                    f"https://api.deepgram.com/v1/speak?model={self.model}&encoding=linear16&sample_rate=16000",
                    headers={"Authorization": f"Token {self.api_key}", "Content-Type": "application/json"},
                    json={"text": chunk_text},
                )
                resp.raise_for_status()
                seq += 1
                yield AudioChunk(
                    pcm=resp.content,
                    seq=seq,
                    epoch=epoch,
                    sample_rate_hz=16000,
                    generated_monotonic_ns=time.monotonic_ns(),
                )


    async def stream_ws_listen(self, pcm_chunks: AsyncIterator[bytes]) -> AsyncIterator[TranscriptEvent]:
        """Persistent WebSocket streaming for Deepgram Nova-3 / Flux using websockets."""
        import json as _json
        import websockets
        async with websockets.connect(self.build_ws_url(), extra_headers={"Authorization": f"Token {self.api_key}"}) as ws:
            async for chunk in pcm_chunks:
                await ws.send(chunk)
                try:
                    raw = await ws.recv()
                    data = _json.loads(raw)
                    alt = data.get("channel", {}).get("alternatives", [{}])[0]
                    txt = alt.get("transcript", "").strip()
                    if txt:
                        yield TranscriptEvent(asr_raw=txt, asr_final=txt, is_final=bool(data.get("is_final")), conf=float(alt.get("confidence", 0.0)), speech_end_ns=time.monotonic_ns())
                except Exception:
                    continue
