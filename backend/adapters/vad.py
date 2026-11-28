"""CPU-Safe VAD & Semantic End-of-Turn Detector Adapters."""

from __future__ import annotations

import re
import numpy as np

from backend.core.contracts import NormalizedFrame, SlotKind, TurnDetector, VADAdapter

_TRAILING_CONJUNCTIONS = re.compile(r"\b(and|or|but|because|so|um|uh|like|near|at|in|on|the|a|my)\s*$", re.IGNORECASE)
_TERMINAL_PUNCT = re.compile(r"[.!?]\s*$")


class HeuristicRMSVAD(VADAdapter):
    """Lightweight CPU VAD combining RMS energy and zero-crossing rate to distinguish speech from steady noise."""

    def __init__(self, energy_threshold_db: float = -38.0) -> None:
        self.energy_threshold_db = energy_threshold_db

    def speech_probability(self, frame: NormalizedFrame) -> float:
        samples = np.frombuffer(frame.pcm_16k_mono, dtype=np.int16).astype(np.float32) / 32768.0
        if len(samples) == 0:
            return 0.0
        rms = float(np.sqrt(np.mean(samples ** 2)))
        if rms < 1e-4:
            return 0.0
        db = 20.0 * np.log10(max(rms, 1e-6))
        # Zero-crossing rate helps separate tonal speech from pure white noise
        zcr = float(np.mean(np.abs(np.diff(np.sign(samples))) > 0))
        energy_score = float(np.clip((db - self.energy_threshold_db) / 22.0, 0.0, 1.0))
        # Pure high-frequency hiss has very high ZCR (> 0.45); voice typically 0.02..0.30
        if zcr > 0.48 and db < -22.0:
            return round(energy_score * 0.25, 3)
        return round(energy_score, 3)


class HeuristicSemanticTurnDetector(TurnDetector):
    """Lightweight semantic EOT probability estimator distinguishing mid-sentence pauses from completions."""

    def semantic_eot_probability(self, partial_text: str, slot_kind: SlotKind) -> float:
        text = (partial_text or "").strip()
        if not text:
            return 0.1
        if _TRAILING_CONJUNCTIONS.search(text):
            return 0.2
        if slot_kind == SlotKind.YES_NO and len(text.split()) <= 3:
            return 0.92
        if slot_kind == SlotKind.DIGITS:
            digit_count = sum(c.isdigit() for c in text)
            if digit_count >= 10:
                return 0.92
            if 1 <= digit_count < 10:
                return 0.22
        if _TERMINAL_PUNCT.search(text) or len(text.split()) >= 5:
            return 0.85
        return 0.55
