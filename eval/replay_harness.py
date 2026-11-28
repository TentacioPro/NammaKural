"""Headless 16 kHz & 8 kHz WAV Replay Harness (Pillar 8, Concept #62).

Generates deterministic synthetic 16 kHz wideband speech-like WAV, 8 kHz narrowband
telephony WAV, and 30-second silence/low-noise WAV fixtures if missing, and replays
them frame-by-frame through live DSP -> VAD -> ASR -> TurnCoordinator -> Orchestrator.
"""

from __future__ import annotations

import asyncio
import time
import wave
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

from backend.core.contracts import AudioFrame
from backend.core.orchestrator import VoiceOrchestrator

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"


def _write_wav(path: Path, samples: np.ndarray, sample_rate_hz: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(samples * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate_hz)
        wf.writeframes(pcm.tobytes())


def ensure_synthetic_wav_fixtures() -> Dict[str, Path]:
    """Generates offline 16kHz wideband, 8kHz narrowband, and 30s silence/noise WAV fixtures."""
    rng = np.random.default_rng(1234)

    # 1. 16 kHz wideband voice-like burst (0.6s tone + 0.8s silence)
    w16 = FIXTURES_DIR / "wideband_16k.wav"
    if not w16.exists():
        t_sp = np.linspace(0, 0.6, int(16000 * 0.6), endpoint=False)
        speech = 0.25 * np.sin(2 * np.pi * 220 * t_sp) + 0.12 * np.sin(2 * np.pi * 440 * t_sp)
        sil = np.zeros(int(16000 * 0.8))
        _write_wav(w16, np.concatenate([speech, sil]), 16000)

    # 2. 8 kHz narrowband telephony burst (0.6s tone + 0.8s silence)
    w8 = FIXTURES_DIR / "narrowband_8k.wav"
    if not w8.exists():
        t_sp = np.linspace(0, 0.6, int(8000 * 0.6), endpoint=False)
        speech = 0.22 * np.sin(2 * np.pi * 260 * t_sp) + 0.10 * np.sin(2 * np.pi * 520 * t_sp)
        sil = np.zeros(int(8000 * 0.8))
        _write_wav(w8, np.concatenate([speech, sil]), 8000)

    # 3. 30-second silence + ultra-low background hiss (-65 dBFS) for hallucination gate
    wsil = FIXTURES_DIR / "silence_30s_16k.wav"
    if not wsil.exists():
        n = 16000 * 30
        noise = rng.normal(0.0, 10 ** (-65.0 / 20.0), n)
        _write_wav(wsil, noise, 16000)

    return {"wideband_16k": w16, "narrowband_8k": w8, "silence_30s": wsil}


def replay_wav_through_pipeline(
    orch: VoiceOrchestrator,
    wav_path: Path,
    session_id: str,
    hint_text: str = "",
    frame_ms: int = 20,
) -> Dict[str, Any]:
    """Replays a WAV file frame-by-frame through live DSP -> VAD -> ASR -> TurnCoordinator."""
    tc = orch.get_coordinator(session_id)
    with wave.open(str(wav_path), "rb") as wf:
        rate = wf.getframerate()
        ch = wf.getnchannels()
        raw_bytes = wf.readframes(wf.getnframes())

    bytes_per_frame = int(rate * (frame_ms / 1000.0)) * ch * 2
    seq = 0
    narrowband_seen = False
    max_vad = 0.0
    eot_triggered = False
    now_ns = time.monotonic_ns()
    step_ns = frame_ms * 1_000_000

    for offset in range(0, len(raw_bytes), bytes_per_frame):
        chunk = raw_bytes[offset : offset + bytes_per_frame]
        if len(chunk) < 4:
            continue
        seq += 1
        frame = AudioFrame(pcm=chunk, rate_hz=rate, ch=ch, codec="pcm16", seq=seq, capture_monotonic_ns=now_ns)
        norm = orch.dsp.process(frame)
        narrowband_seen = narrowband_seen or norm.narrowband
        prob = orch.vad.speech_probability(norm)
        max_vad = max(max_vad, prob)
        orch.asr.transcribe_frame(norm, epoch=tc.epoch, hint_text=hint_text if prob >= 0.45 else None)
        tev = tc.on_audio_activity(speech_prob=prob, now_ns=now_ns)
        if tev.action == "end_of_turn":
            eot_triggered = True
        now_ns += step_ns

    final_ev = orch.asr.finalize(epoch=tc.epoch, speech_end_ns=now_ns, hint_text=hint_text if max_vad >= 0.45 else None)
    return {
        "wav": wav_path.name,
        "frames_replayed": seq,
        "narrowband_flag": narrowband_seen,
        "max_vad_prob": round(max_vad, 3),
        "eot_triggered": eot_triggered,
        "asr_final": final_ev.asr_final,
        "asr_conf": final_ev.conf,
    }
