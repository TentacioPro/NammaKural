"""Production Upgrade Test Suite: Tool Engine, Multi-Intent, RBAC, Attachments, Plivo, HMAC TURN, Canary Rollback, Diagnostics & WebSocket."""

import asyncio
import base64
import io
import unittest
import wave

import numpy as np
from fastapi.testclient import TestClient

from backend.adapters.providers.plivo import build_plivo_stream_xml, parse_plivo_media_event
from backend.api.app import create_app
from backend.core.contracts import SideEffectClass, ToolCallSpec
from backend.core.security import mint_turn_hmac_credentials
from backend.core.tool_engine import DynamicToolEngine


class TestProductionFeatures(unittest.TestCase):
    def setUp(self) -> None:
        self.app = create_app(db_path=":memory:")
        self.client = TestClient(self.app)

    def test_pillar5_tool_engine_prefetch_dedup_parallel_and_stale_drop(self) -> None:
        engine = DynamicToolEngine(progress_bridge_threshold_ms=50.0)
        calls = {"count": 0}
        bridges = []

        async def slow_lookup(args):
            calls["count"] += 1
            await asyncio.sleep(0.08)
            return {"agency": "North Water Works", "q": args.get("q")}

        async def fast_dup_check(args):
            return {"duplicates": 0}

        async def on_bridge(msg: str):
            bridges.append(msg)

        engine.register("lookup_jurisdiction", slow_lookup)
        engine.register("check_duplicate_cases", fast_dup_check)

        async def _run():
            # 1. Speculative prefetch on high-conf partial (>= 0.85)
            spec = ToolCallSpec(name="lookup_jurisdiction", arguments={"q": "Ward 12"}, epoch=1, side_effect_class=SideEffectClass.READ_ONLY)
            prefetched = await engine.speculative_prefetch(spec, partial_confidence=0.90)
            self.assertTrue(prefetched)
            # In-flight coalescing: execute_one shares the in-flight task
            out = await engine.execute_one(spec, is_epoch_current=lambda e: e == 1, on_progress_bridge=on_bridge)
            self.assertTrue(out.ok)
            self.assertTrue(out.coalesced)
            self.assertEqual(calls["count"], 1)

            # 2. Parallel read-only aggregation
            specs = [
                ToolCallSpec(name="lookup_jurisdiction", arguments={"q": "Ward 14"}, epoch=2, side_effect_class=SideEffectClass.READ_ONLY),
                ToolCallSpec(name="check_duplicate_cases", arguments={"loc": "Ward 14"}, epoch=2, side_effect_class=SideEffectClass.READ_ONLY),
            ]
            outs = await engine.execute_parallel_readonly(specs, is_epoch_current=lambda e: e == 2, on_progress_bridge=on_bridge)
            self.assertEqual(len(outs), 2)
            self.assertTrue(all(o.ok for o in outs))
            self.assertGreaterEqual(len(bridges), 1)  # Progressive narration fired when > 50ms

            # 3. Stale epoch drops result cleanly
            stale_spec = ToolCallSpec(name="check_duplicate_cases", arguments={"loc": "Ward 99"}, epoch=2, side_effect_class=SideEffectClass.READ_ONLY)
            stale_out = await engine.execute_one(stale_spec, is_epoch_current=lambda e: e == 3)
            self.assertTrue(stale_out.dropped_stale)

        asyncio.run(_run())

    def test_multi_intent_decomposition_and_wav_upload_lab(self) -> None:
        r = self.client.post(
            "/v1/studio/lab/nlu",
            json={"text": "There is a pothole and a street light broken in Ward 12 Market Square"},
        )
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertGreaterEqual(len(d["multi_intent_decomposed"]), 2)

        # Build a small 8 kHz WAV in memory and upload to WAV replay lab
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(8000)
            t = np.linspace(0, 0.25, 2000, endpoint=False)
            pcm = (0.25 * np.sin(2 * np.pi * 250 * t) * 32767).astype(np.int16)
            wf.writeframes(pcm.tobytes())
        wav_b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        rw = self.client.post("/v1/studio/lab/wav-replay", json={"filename": "test8k.wav", "wav_b64": wav_b64, "hint_text": "pothole in Ward 12"})
        self.assertEqual(rw.status_code, 200)
        self.assertTrue(rw.json()["narrowband"])

    def test_hmac_turn_plivo_xml_and_canary_rollback(self) -> None:
        ice = self.client.get("/v1/webrtc/ice-servers")
        self.assertEqual(ice.status_code, 200)
        self.assertIn("credential", ice.json())
        self.assertIn(":ovd", ice.json()["username"])

        plivo = self.client.get("/v1/telephony/plivo/answer?CallUUID=call-42")
        self.assertEqual(plivo.status_code, 200)
        self.assertIn("<Stream bidirectional=\"true\"", plivo.text)
        self.assertIn("/ws/telephony/plivo/call-42", plivo.text)

        # Update agent config and roll back canary
        r_upd = self.client.post("/v1/studio/agent/config", json={"critical_readback_rate": 0.65})
        self.assertEqual(r_upd.status_code, 200)
        self.assertEqual(r_upd.json()["agent_settings"]["critical_readback_rate"], 0.65)

        r_rb = self.client.post("/v1/studio/ops/rollback")
        self.assertEqual(r_rb.status_code, 200)
        self.assertEqual(r_rb.json()["agent_settings"]["critical_readback_rate"], 0.75)

    def test_attachments_consent_gate_and_rbac(self) -> None:
        sid = "att-sess-1"
        payload = base64.b64encode(b"fake-png-bytes").decode("ascii")
        # Blocked without consent
        r_no = self.client.post(f"/v1/studio/sessions/{sid}/attachments", json={"filename": "photo.png", "mime_type": "image/png", "content_b64": payload})
        self.assertEqual(r_no.status_code, 403)

        self.client.post(f"/v1/sessions/{sid}/consent", json={"granted": True})
        r_ok = self.client.post(f"/v1/studio/sessions/{sid}/attachments", json={"filename": "photo.png", "mime_type": "image/png", "content_b64": payload})
        self.assertEqual(r_ok.status_code, 200)
        self.assertTrue(r_ok.json()["accepted"])

        # Disallowed MIME rejected
        r_bad = self.client.post(f"/v1/studio/sessions/{sid}/attachments", json={"filename": "bad.exe", "mime_type": "application/x-msdownload", "content_b64": payload})
        self.assertEqual(r_bad.status_code, 400)

        # RBAC blocks invalid role header
        r_forb = self.client.post("/v1/studio/ops/controls", json={"kill_switch": True}, headers={"X-Operator-Role": "guest"})
        self.assertEqual(r_forb.status_code, 403)

    def test_provider_presets_probes_and_rubric(self) -> None:
        r_p = self.client.post("/v1/studio/ops/providers", json={"layer": "preset", "provider": "gemma4_e2b"})
        self.assertEqual(r_p.status_code, 200)
        self.assertEqual(r_p.json()["preset"], "gemma4_e2b")

        probes = self.client.get("/v1/studio/ops/probes")
        self.assertEqual(probes.status_code, 200)
        self.assertEqual(probes.json()["probes"]["sqlite_store"]["status"], "healthy")

        rub = self.client.post("/v1/studio/analytics/rubric", json={"session_id": "s1", "naturalness_1_to_5": 5, "barge_in_quality_1_to_5": 4, "accuracy_1_to_5": 5})
        self.assertEqual(rub.status_code, 200)
        self.assertEqual(rub.json()["total_reviews"], 1)


if __name__ == "__main__":
    unittest.main()
