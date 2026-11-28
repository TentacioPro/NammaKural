"""Plivo Telephony Audio Streaming Bridge (<Stream> XML + Bidirectional 8 kHz WebSocket).

Converts Plivo's 8 kHz base64 media payloads into AudioFrame(rate_hz=8000) so
PolyphaseDSPProcessor resamples cleanly to 16 kHz while preserving narrowband=True.
"""

from __future__ import annotations

import base64
import time
from typing import Any, Dict, Optional

from backend.core.contracts import AudioFrame


def build_plivo_stream_xml(ws_stream_url: str, extra_headers: Optional[str] = None) -> str:
    """Returns valid Plivo XML to connect an inbound/outbound phone call to our WebSocket."""
    hdr_attr = f' extraHeaders="{extra_headers}"' if extra_headers else ""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        "<Response>\n"
        f'  <Stream bidirectional="true" audioTrack="inbound" contentType="audio/x-l16;rate=8000" '
        f'keepCallAlive="true"{hdr_attr}>{ws_stream_url}</Stream>\n'
        "</Response>"
    )


def parse_plivo_media_event(msg: Dict[str, Any], seq: int) -> Optional[AudioFrame]:
    """Parses a Plivo WebSocket 'media' event into an immutable 8 kHz AudioFrame."""
    if msg.get("event") != "media":
        return None
    payload_b64 = msg.get("media", {}).get("payload", "")
    if not payload_b64:
        return None
    pcm = base64.b64decode(payload_b64)
    return AudioFrame(
        pcm=pcm,
        rate_hz=8000,
        ch=1,
        codec="pcm16_8k_plivo",
        seq=seq,
        capture_monotonic_ns=time.monotonic_ns(),
    )


def build_plivo_play_audio_event(pcm_8k: bytes, stream_id: str) -> Dict[str, Any]:
    """Wraps outbound 8 kHz PCM audio for Plivo bidirectional WebSocket playback."""
    return {
        "event": "playAudio",
        "media": {
            "contentType": "audio/x-l16",
            "sampleRate": 8000,
            "payload": base64.b64encode(pcm_8k).decode("ascii"),
        },
        "streamId": stream_id,
    }


def build_plivo_clear_audio_event(stream_id: str) -> Dict[str, Any]:
    """Flushes Plivo outbound playback buffer immediately on committed barge-in."""
    return {"event": "clearAudio", "streamId": stream_id}
