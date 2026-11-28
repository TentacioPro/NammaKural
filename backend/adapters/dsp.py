"""Audio DSP Adapter: Polyphase Resampling, Narrowband Provenance, Duplicate DSP Detection & Comfort Noise.

Implements Pillar 1 (Concepts #2-#5):
- True polyphase resampling via scipy.signal.resample_poly to 16 kHz mono PCM16
- Preserves narrowband=True for 8 kHz telephony streams (never relabels headers)
- Detects client getUserMedia DSP flags and disables duplicate server DSP automatically
- Generates opt-in -55 dBFS pink comfort noise isolated from inbound VAD/ASR
"""

from __future__ import annotations

import math
from math import gcd
from typing import Dict, Optional

import numpy as np
from scipy.signal import resample_poly

from backend.core.contracts import AudioFrame, DSPProcessor, NormalizedFrame


class PolyphaseDSPProcessor(DSPProcessor):
    def __init__(
        self,
        target_rate_hz: int = 16000,
        comfort_noise_enabled: bool = False,
        comfort_noise_dbfs: float = -55.0,
    ) -> None:
        self.target_rate_hz = target_rate_hz
        self.comfort_noise_enabled = comfort_noise_enabled
        self.comfort_noise_dbfs = comfort_noise_dbfs
        self.last_server_dsp_state: Dict[str, bool] = {
            "server_aec": True,
            "server_ns": True,
            "server_agc": True,
        }

    def process(self, frame: AudioFrame, client_dsp_flags: Optional[Dict[str, bool]] = None) -> NormalizedFrame:
        # Duplicate DSP detection: disable server DSP whenever client already enabled it
        flags = client_dsp_flags or {}
        self.last_server_dsp_state = {
            "server_aec": not bool(flags.get("echoCancellation", False)),
            "server_ns": not bool(flags.get("noiseSuppression", False)),
            "server_agc": not bool(flags.get("autoGainControl", False)),
        }

        samples = np.frombuffer(frame.pcm, dtype=np.int16).astype(np.float32)
        if frame.ch > 1 and len(samples) >= frame.ch:
            samples = samples.reshape(-1, frame.ch).mean(axis=1)

        narrowband = frame.rate_hz <= 8000

        # True polyphase resampling if source sample rate != 16 kHz
        if frame.rate_hz != self.target_rate_hz and len(samples) > 0:
            g = gcd(self.target_rate_hz, frame.rate_hz)
            up = self.target_rate_hz // g
            down = frame.rate_hz // g
            samples = resample_poly(samples, up, down).astype(np.float32)

        # Estimate RMS noise floor in dBFS
        if len(samples) > 0:
            rms = float(np.sqrt(np.mean((samples / 32768.0) ** 2)))
            noise_floor_db = 20.0 * math.log10(max(rms, 1e-6))
        else:
            noise_floor_db = -120.0

        pcm_out = np.clip(samples, -32768, 32767).astype(np.int16).tobytes()
        return NormalizedFrame(
            pcm_16k_mono=pcm_out,
            orig_rate_hz=frame.rate_hz,
            narrowband=narrowband,
            noise_floor_db=round(noise_floor_db, 2),
            seq=frame.seq,
            capture_monotonic_ns=frame.capture_monotonic_ns,
        )

    def generate_comfort_noise(self, duration_ms: int = 200) -> bytes:
        """Opt-in -55 dBFS pink-filtered comfort noise for outbound silence (isolated from VAD/ASR)."""
        n_samples = int(self.target_rate_hz * (duration_ms / 1000.0))
        if not self.comfort_noise_enabled or n_samples <= 0:
            return b"\x00\x00" * max(n_samples, 0)
        rng = np.random.default_rng(42)
        white = rng.standard_normal(n_samples)
        # Simple 1/f pink approximation via FFT shaping
        freqs = np.fft.rfftfreq(n_samples)
        spectrum = np.fft.rfft(white)
        scale = 1.0 / np.maximum(np.sqrt(freqs), 1e-3)
        scale[0] = 0.0
        pink = np.fft.irfft(spectrum * scale, n=n_samples)
        pink = pink / (np.sqrt(np.mean(pink ** 2)) + 1e-9)
        target_rms = 10.0 ** (self.comfort_noise_dbfs / 20.0)
        pcm = np.clip(pink * target_rms * 32767.0, -32768, 32767).astype(np.int16)
        return pcm.tobytes()
