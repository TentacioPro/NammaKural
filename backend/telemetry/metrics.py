"""Low-Cardinality Prometheus Metrics Registry, Conversational KPIs & Client+Server Diagnostics.

Implements Pillar 8 (Concepts #59-#65):
- Two-clock client monotonic TTFA via POST /v1/telemetry/playback
  (rejects deltas < 0 or > 60000 ms; returns None for injected text turns)
- Low-cardinality route templates ONLY (fixed 'unmatched' for 404s; never raw paths or session_id)
- Live conversational & agent quality KPIs:
  - EER (Entity Error Rate)
  - FIR (False Interruption Rate) & MIR (Missed Interruption Rate)
  - Dead-Air Ratio
  - Hallucination-on-Silence %
  - WebSocket RTT (ping/pong)
- Time-series ring buffer for Grafana-style live charts
- Per-session Client + Server diagnostic event stream (ElevenLabs Agents Debugger style)
- Blinded Human Listening Rubric store for worst-5% (P95) reviews
"""

from __future__ import annotations

import math
import threading
import time
from collections import defaultdict, deque
from typing import Any, Deque, Dict, List, Optional, Tuple


_ALLOWED_LABELS = {"route", "method", "status", "stage", "channel", "direction"}


def _percentile(sorted_vals: List[float], p: float) -> float:
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * (p / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return round(sorted_vals[int(k)], 2)
    return round(sorted_vals[f] * (c - k) + sorted_vals[c] * (k - f), 2)


class MetricsRegistry:
    def __init__(self, ring_size: int = 1000) -> None:
        self._lock = threading.Lock()
        self._counters: Dict[Tuple[str, Tuple[Tuple[str, str], ...]], float] = defaultdict(float)
        self._gauges: Dict[str, float] = defaultdict(float)
        self._stage_samples: Dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=ring_size))
        self._ttfa_samples: Deque[float] = deque(maxlen=ring_size)
        self._ttfa_series: Deque[Dict[str, Any]] = deque(maxlen=120)
        self._ws_rtt_samples: Deque[float] = deque(maxlen=200)
        self._ttfa_rejected: int = 0

        # Conversational & voice physics KPIs
        self._entity_total: int = 0
        self._entity_errors: int = 0
        self._barge_total: int = 0
        self._barge_false: int = 0
        self._barge_missed: int = 0
        self._silence_checks: int = 0
        self._silence_hallucinations: int = 0
        self._dead_air_ms: float = 0.0
        self._total_call_ms: float = 0.0

        # Client + Server real-time diagnostic event log (per session, bounded)
        self._diag_events: Dict[str, Deque[Dict[str, Any]]] = defaultdict(lambda: deque(maxlen=200))
        # Blinded Human Listening Rubric reviews
        self._rubric_reviews: Deque[Dict[str, Any]] = deque(maxlen=100)

    def _sanitize_labels(self, labels: Optional[Dict[str, str]]) -> Tuple[Tuple[str, str], ...]:
        if not labels:
            return ()
        return tuple((k, str(v)[:64]) for k, v in sorted(labels.items()) if k in _ALLOWED_LABELS)

    def inc_counter(self, name: str, labels: Optional[Dict[str, str]] = None, amount: float = 1.0) -> None:
        key = (name, self._sanitize_labels(labels))
        with self._lock:
            self._counters[key] += amount

    def set_gauge(self, name: str, value: float) -> None:
        with self._lock:
            self._gauges[name] = float(value)

    def observe_stage(self, stage: str, duration_ms: float) -> None:
        if 0.0 <= duration_ms <= 60000.0:
            with self._lock:
                self._stage_samples[stage].append(float(duration_ms))

    def observe_ws_rtt(self, rtt_ms: float) -> None:
        if 0.0 <= rtt_ms <= 10000.0:
            with self._lock:
                self._ws_rtt_samples.append(float(rtt_ms))

    def record_entity_outcome(self, total: int = 1, errors: int = 0) -> None:
        with self._lock:
            self._entity_total += max(0, total)
            self._entity_errors += max(0, errors)

    def record_interruption(self, false_interruption: bool = False, missed_interruption: bool = False) -> None:
        with self._lock:
            self._barge_total += 1
            if false_interruption:
                self._barge_false += 1
            if missed_interruption:
                self._barge_missed += 1

    def record_silence_check(self, hallucinated: bool = False) -> None:
        with self._lock:
            self._silence_checks += 1
            if hallucinated:
                self._silence_hallucinations += 1

    def record_call_airtime(self, dead_air_ms: float, total_ms: float) -> None:
        with self._lock:
            self._dead_air_ms += max(0.0, dead_air_ms)
            self._total_call_ms += max(0.0, total_ms)

    def log_diagnostic_event(
        self,
        session_id: str,
        side: str,  # client | server
        event_type: str,
        payload: Dict[str, Any],
    ) -> None:
        entry = {
            "ts_ms": round(time.time() * 1000.0, 1),
            "side": side,
            "event_type": event_type,
            "payload": payload,
        }
        with self._lock:
            self._diag_events[session_id].append(entry)

    def get_diagnostic_events(self, session_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self._diag_events.get(session_id, []))[-limit:]

    def add_listening_review(self, review: Dict[str, Any]) -> None:
        with self._lock:
            self._rubric_reviews.append({**review, "ts_utc": time.time()})

    def list_listening_reviews(self) -> List[Dict[str, Any]]:
        with self._lock:
            return list(reversed(self._rubric_reviews))

    def record_client_ttfa(
        self,
        speech_end_client_monotonic_ms: Optional[float],
        first_audio_play_client_monotonic_ms: Optional[float],
        injected_text_turn: bool = False,
    ) -> Optional[float]:
        if injected_text_turn:
            return None
        if speech_end_client_monotonic_ms is None or first_audio_play_client_monotonic_ms is None:
            self._ttfa_rejected += 1
            raise ValueError("Missing client monotonic timestamps")
        delta_ms = float(first_audio_play_client_monotonic_ms) - float(speech_end_client_monotonic_ms)
        if delta_ms < 0.0 or delta_ms > 60000.0:
            self._ttfa_rejected += 1
            raise ValueError(f"Rejected out-of-bounds TTFA delta: {delta_ms:.2f} ms")
        with self._lock:
            self._ttfa_samples.append(delta_ms)
            self._ttfa_series.append({"ts_ms": round(time.time() * 1000.0), "ttfa_ms": round(delta_ms, 2)})
        return round(delta_ms, 2)

    def _quality_kpis_unlocked(self) -> Dict[str, float]:
        eer = (self._entity_errors / self._entity_total * 100.0) if self._entity_total else 0.0
        fir = (self._barge_false / self._barge_total * 100.0) if self._barge_total else 0.0
        mir = (self._barge_missed / self._barge_total * 100.0) if self._barge_total else 0.0
        hall = (self._silence_hallucinations / self._silence_checks * 100.0) if self._silence_checks else 0.0
        dead_air = (self._dead_air_ms / self._total_call_ms * 100.0) if self._total_call_ms > 0 else 0.0
        rtt_sorted = sorted(self._ws_rtt_samples)
        return {
            "eer_pct": round(eer, 2),
            "fir_pct": round(fir, 2),
            "mir_pct": round(mir, 2),
            "hallucination_on_silence_pct": round(hall, 2),
            "dead_air_ratio_pct": round(dead_air, 2),
            "ws_rtt_p50_ms": _percentile(rtt_sorted, 50),
        }

    def summary(self) -> Dict[str, Any]:
        with self._lock:
            ttfa_sorted = sorted(self._ttfa_samples)
            stages = {}
            for stage, vals in self._stage_samples.items():
                sv = sorted(vals)
                stages[stage] = {
                    "count": len(sv),
                    "p50_ms": _percentile(sv, 50),
                    "p90_ms": _percentile(sv, 90),
                    "p95_ms": _percentile(sv, 95),
                    "p99_ms": _percentile(sv, 99),
                }
            return {
                "ttfa_client_monotonic_ms": {
                    "count": len(ttfa_sorted),
                    "rejected_count": self._ttfa_rejected,
                    "p50": _percentile(ttfa_sorted, 50),
                    "p90": _percentile(ttfa_sorted, 90),
                    "p95": _percentile(ttfa_sorted, 95),
                    "p99": _percentile(ttfa_sorted, 99),
                },
                "ttfa_series": list(self._ttfa_series),
                "stages": stages,
                "quality_kpis": self._quality_kpis_unlocked(),
                "gauges": dict(self._gauges),
            }

    def export_prometheus_text(self) -> str:
        lines: List[str] = []
        with self._lock:
            kpis = self._quality_kpis_unlocked()
            lines.append("# HELP ovd_active_sessions Current active voice sessions")
            lines.append("# TYPE ovd_active_sessions gauge")
            lines.append(f"ovd_active_sessions {self._gauges.get('active_sessions', 0.0)}")

            lines.append("# HELP ovd_ttfa_rejected_total Rejected out-of-bounds client TTFA telemetry reports")
            lines.append("# TYPE ovd_ttfa_rejected_total counter")
            lines.append(f"ovd_ttfa_rejected_total {self._ttfa_rejected}")

            for k_name, k_val in kpis.items():
                lines.append(f"# TYPE ovd_{k_name} gauge")
                lines.append(f"ovd_{k_name} {k_val}")

            for (name, labels), val in sorted(self._counters.items()):
                if labels:
                    lbl_str = ",".join(f'{k}="{v}"' for k, v in labels)
                    lines.append(f"{name}{{{lbl_str}}} {val}")
                else:
                    lines.append(f"{name} {val}")

            ttfa_sorted = sorted(self._ttfa_samples)
            lines.append("# HELP ovd_client_ttfa_ms Client monotonic TTFA quantiles in ms")
            lines.append("# TYPE ovd_client_ttfa_ms summary")
            for q_lbl, q_val in (("0.5", 50), ("0.9", 90), ("0.95", 95), ("0.99", 99)):
                lines.append(f'ovd_client_ttfa_ms{{quantile="{q_lbl}"}} {_percentile(ttfa_sorted, q_val)}')
            lines.append(f"ovd_client_ttfa_ms_count {len(ttfa_sorted)}")

            for stage, vals in sorted(self._stage_samples.items()):
                sv = sorted(vals)
                lines.append(f'ovd_stage_latency_ms{{stage="{stage}",quantile="0.5"}} {_percentile(sv, 50)}')
                lines.append(f'ovd_stage_latency_ms{{stage="{stage}",quantile="0.95"}} {_percentile(sv, 95)}')
        return "\n".join(lines) + "\n"
