"""Streaming TTS Adapter (Zero-Key CPU Synthesizer with First-Chunk Streaming & Epoch Cancellation)."""

from __future__ import annotations

import asyncio
import time
from typing import AsyncIterator, Callable, Optional

import numpy as np

from backend.core.contracts import AudioChunk, SpokenPlan, StreamingTTSAdapter


class LocalCPUStreamingTTS(StreamingTTSAdapter):
    """Generates clean 16 kHz PCM16 audio chunks per spoken clause with instant epoch cancellation.

    Swap with Piper ONNX, Kokoro, or any cloud streaming TTS via config/providers.yaml.
    """

    def __init__(self, sample_rate_hz: int = 16000) -> None:
        self.sample_rate_hz = sample_rate_hz

    async def synthesize_stream(
        self,
        plan: SpokenPlan,
        epoch: int,
        is_epoch_valid: Optional[Callable[[int], bool]] = None,
    ) -> AsyncIterator[AudioChunk]:
        seq = 0
        for chunk_text in plan.chunks:
            if is_epoch_valid and not is_epoch_valid(epoch):
                return
            # Approximate natural speech duration scaled by speaking_rate (e.g. 0.75x for critical readback)
            word_count = max(1, len(chunk_text.split()))
            duration_s = min(0.18 * word_count / max(plan.speaking_rate, 0.5), 0.6)
            n_samples = int(self.sample_rate_hz * duration_s)
            t = np.linspace(0.0, duration_s, n_samples, endpoint=False)
            # Soft, pleasant formant-like harmonic envelope so playback is audible in Studio UI without harshness
            base_freq = 210.0 if plan.speaking_rate < 0.9 else 240.0
            wave = (
                0.12 * np.sin(2.0 * np.pi * base_freq * t)
                + 0.06 * np.sin(2.0 * np.pi * (base_freq * 1.5) * t)
            )
            env = np.hanning(n_samples) if n_samples > 4 else np.ones(n_samples)
            pcm = np.clip(wave * env * 32767.0, -32768, 32767).astype(np.int16).tobytes()

            seq += 1
            yield AudioChunk(
                pcm=pcm,
                seq=seq,
                epoch=epoch,
                sample_rate_hz=self.sample_rate_hz,
                generated_monotonic_ns=time.monotonic_ns(),
            )
            await asyncio.sleep(0)
