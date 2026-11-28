"""Tests for Tamil/Tanglish Agglutinative NLU, Tamil Spoken Digits PII Scrubbing & Bounded Recursive Self-Improvement Loop."""

import unittest
from pathlib import Path
import yaml
from fastapi.testclient import TestClient

from backend.adapters.nlu import LocalEntityGraphNLU
from backend.api.app import create_app
from backend.core.contracts import TranscriptEvent
from backend.core.privacy_firewall import PrivacyFirewall

ROOT = Path(__file__).resolve().parent.parent


class TestTamilAndSelfImprovement(unittest.TestCase):
    def test_tamil_tanglish_agglutinative_resolution_and_spoken_digits(self) -> None:
        ta_locale = yaml.safe_load((ROOT / "config/locales/tamil_tanglish.yaml").read_text())
        ta_vocab = yaml.safe_load((ROOT / "config/vocab_packs/v1/tamil_civic_pack.yaml").read_text())

        # 1. Spoken Tamil/Tanglish digits scrubbed by PrivacyFirewall
        fw = PrivacyFirewall(ta_locale)
        res_pii = fw.scrub("En number onbathu ettu ezhu aaru anju naalu moonu rendu onnu poojyam")
        self.assertIn("[REDACTED_PHONE]", res_pii.redacted_text)
        self.assertEqual(res_pii.extracted_digits_for_slot, "9876543210")

        # 2. Agglutinative Tanglish + Tamil script resolution (e.g. 'velacheryla', 'thanniyila', 'தண்ணீர்ல')
        nlu = LocalEntityGraphNLU(ta_vocab, ta_locale)
        ev = TranscriptEvent(
            asr_raw="Velacheryla thanniyila romba leak irukku, add yar pakkathula",
            asr_final="Velacheryla thanniyila romba leak irukku",
            is_final=True,
            conf=0.88,
            speech_end_ns=0,
        )
        resolved = nlu.resolve(ev, active_slot="location_address")
        self.assertEqual(resolved.validated_slots.get("jurisdiction"), "Greater Chennai Corporation - Zone 13 (Adyar)")
        self.assertEqual(resolved.validated_slots.get("category"), "water_supply")
        self.assertEqual(resolved.validated_slots.get("target_agency"), "CMWSSB (Chennai Metrowater) - Area 13")

    def test_bounded_recursive_self_improvement_loop_and_stop_conditions(self) -> None:
        app = create_app(db_path=":memory:")
        client = TestClient(app)

        # 1. Run loop with zero OOV signals -> immediately hits STOP_NO_NEW_SIGNALS
        r0 = client.post("/v1/studio/improve/run", json={"max_iterations": 3}, headers={"X-Operator-Role": "admin"})
        self.assertEqual(r0.status_code, 200)
        self.assertEqual(r0.json()["stop_reason"], "STOP_NO_NEW_SIGNALS")
        self.assertEqual(r0.json()["iterations_executed"], 1)

        # 2. Create a live OOV correction via mid-flight slot patch -> loop harvests, compiles, QA-gates, promotes, and then stops cleanly
        sid = "imp-sess-1"
        client.post(f"/v1/sessions/{sid}/consent", json={"granted": True})
        client.post(f"/v1/sessions/{sid}/turn", json={"text": "Leaking pipe in Ward 12 Market Square"})
        client.patch(f"/v1/sessions/{sid}/slots", json={"patches": {"location_address": "Ward 12 Anna Salai"}})

        r1 = client.post("/v1/studio/improve/run", json={"max_iterations": 3}, headers={"X-Operator-Role": "admin"})
        self.assertEqual(r1.status_code, 200)
        data = r1.json()
        self.assertTrue(data["iterations"][0]["qa_passed"])
        self.assertEqual(data["iterations"][0]["promoted_vocab_version"], "1.0.1")
        self.assertEqual(data["stop_reason"], "STOP_NO_NEW_SIGNALS")  # Stops cleanly on iteration 2!


if __name__ == "__main__":
    unittest.main()
