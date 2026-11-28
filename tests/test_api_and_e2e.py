"""End-to-End Integration Tests: FastAPI API, Two-Clock TTFA, Post-Call Outbox, Vocab Trainer & Ops."""

import unittest
from fastapi.testclient import TestClient

from backend.api.app import create_app


class TestEndToEndAPI(unittest.TestCase):
    def setUp(self) -> None:
        self.app = create_app(db_path=":memory:")
        self.client = TestClient(self.app)

    def test_health_and_studio_console(self) -> None:
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["runtime_tier"], "tier0_cpu_zero_key")

        html = self.client.get("/")
        self.assertEqual(html.status_code, 200)
        self.assertIn("Open-Voice-Drafter Studio", html.text)

    def test_consent_gate_full_intake_and_honest_post_call_dispatch(self) -> None:
        sid = "e2e-sess-1"
        # Before consent, agent asks for consent
        r0 = self.client.post(f"/v1/sessions/{sid}/turn", json={"text": "Water leak in Ward 12"})
        self.assertEqual(r0.status_code, 200)
        self.assertTrue(any(w in r0.json()["display_text"].lower() for w in ("consent", "okay if i", "get started")))

        # Grant consent
        rc = self.client.post(f"/v1/sessions/{sid}/consent", json={"granted": True})
        self.assertTrue(rc.json()["consent_granted"])

        # Turn 1 over-answering
        r1 = self.client.post(
            f"/v1/sessions/{sid}/turn",
            json={"text": "My name is Priya Nair, phone 9876543210, leaking pipe in Ward 12 Market Square for 3 days."},
        )
        d1 = r1.json()
        self.assertEqual(d1["missing_slots"], [])
        self.assertIn("phone_digits", d1["redactions_applied"])

        # Double confirmation -> seals draft -> outbox worker marks CHANNEL_OPENED (submitted=False)
        self.client.post(f"/v1/sessions/{sid}/turn", json={"text": "Yes, prepare it."})
        r3 = self.client.post(f"/v1/sessions/{sid}/turn", json={"text": "Confirmed."})
        self.assertEqual(r3.json()["case_status"], "CHANNEL_OPENED")

        # Verify Ops state shows case, completed outbox, and audit log
        ops = self.client.get("/v1/studio/ops/state").json()
        self.assertEqual(len(ops["cases"]), 1)
        self.assertFalse(ops["cases"][0]["handoff_package"]["submitted"])
        self.assertEqual(ops["outbox"][0]["status"], "COMPLETED")

    def test_two_clock_ttfa_validation_and_low_cardinality_prometheus(self) -> None:
        # Valid TTFA
        r_ok = self.client.post(
            "/v1/telemetry/playback",
            json={"speech_end_client_monotonic_ms": 1000.0, "first_audio_play_client_monotonic_ms": 1245.5},
        )
        self.assertEqual(r_ok.status_code, 200)
        self.assertEqual(r_ok.json()["ttfa_ms"], 245.5)

        # Injected text turn returns null
        r_txt = self.client.post("/v1/telemetry/playback", json={"injected_text_turn": True})
        self.assertEqual(r_txt.status_code, 200)
        self.assertIsNone(r_txt.json()["ttfa_ms"])

        # Negative or > 60s delta rejected with 400
        r_bad = self.client.post(
            "/v1/telemetry/playback",
            json={"speech_end_client_monotonic_ms": 2000.0, "first_audio_play_client_monotonic_ms": 1900.0},
        )
        self.assertEqual(r_bad.status_code, 400)

        # Hit a 404 path and verify Prometheus records 'unmatched' instead of raw path
        self.client.get("/nonexistent-high-cardinality-12345")
        prom = self.client.get("/metrics").text
        self.assertIn('route="unmatched"', prom)
        self.assertNotIn("nonexistent-high-cardinality-12345", prom)

    def test_vocab_trainer_blocks_denylist_and_promotes_valid(self) -> None:
        dataset = (
            '{"slot":"location_address","wrong":"buss stand","right":"Bus Stand"}\n'
            '{"slot":"category","wrong":"no","right":"yes"}\n'
        )
        r = self.client.post(
            "/v1/studio/vocab/train",
            json={"dataset_content": dataset, "dataset_format": "jsonl", "auto_promote": True},
        )
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertTrue(data["gate_report"]["passed"])
        self.assertEqual(data["gate_report"]["denylist_violations"], 0)
        self.assertEqual(len(data["blocked_by_denylist"]), 1)
        self.assertEqual(data["active_version"], "1.0.1")

    def test_component_lab_dsp_narrowband(self) -> None:
        r = self.client.post("/v1/studio/lab/dsp", json={"sample_rate_hz": 8000, "duration_ms": 200})
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertTrue(d["narrowband"])
        self.assertEqual(d["target_rate_hz"], 16000)
        self.assertFalse(d["server_dsp_active"]["server_aec"])


if __name__ == "__main__":
    unittest.main()
