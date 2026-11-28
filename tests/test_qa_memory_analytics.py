"""End-to-End Tests for Live ToolEngine/MCP/Sentiment Wiring, Runtime Memory/Transcripts, Post-Call Analytics & 3-Layer Voice QA Simulator."""

import unittest
from fastapi.testclient import TestClient

from backend.api.app import create_app


class TestLiveWiringMemoryAndQA(unittest.TestCase):
    def setUp(self) -> None:
        self.app = create_app(db_path=":memory:")
        self.client = TestClient(self.app)

    def test_live_tools_sentiment_memory_transcripts_and_post_call_analytics(self) -> None:
        sid = "live-wire-1"
        self.client.post(f"/v1/sessions/{sid}/consent", json={"granted": True})

        # Turn 1 fires live DynamicToolEngine parallel read-only tools + persists turn & Working Memory
        r1 = self.client.post(
            f"/v1/sessions/{sid}/turn",
            json={"text": "My name is Priya Nair, phone 9876543210, leaking pipe in Ward 12 Market Square for 3 days."},
        )
        self.assertEqual(r1.status_code, 200)
        d1 = r1.json()
        tool_names = [t["name"] for t in d1["tools_invoked"]]
        self.assertIn("check_duplicate_cases", tool_names)
        self.assertIn("mission_state_card", d1["working_memory"])

        # Double confirm to seal case
        self.client.post(f"/v1/sessions/{sid}/turn", json={"text": "Yes."})
        self.client.post(f"/v1/sessions/{sid}/turn", json={"text": "Confirmed."})

        # Runtime Memory & Persisted Transcript Inspector
        mem = self.client.get(f"/v1/studio/memory/{sid}")
        self.assertEqual(mem.status_code, 200)
        mdata = mem.json()
        self.assertEqual(len(mdata["persisted_turns"]), 3)
        # Verify PII was scrubbed in persisted turns!
        self.assertNotIn("9876543210", mdata["persisted_turns"][0]["asr_raw_redacted"])

        # Post-Call Data Collection Analytics Funnel
        an = self.client.get("/v1/studio/analytics/post-call")
        self.assertEqual(an.status_code, 200)
        adata = an.json()
        self.assertEqual(adata["sealed_cases"], 1)
        self.assertEqual(adata["task_success_rate_pct"], 100.0)
        self.assertEqual(adata["slot_fill_funnel_pct"]["location_address"], 100.0)

        # Layer 3: Promote live session into permanent QA regression suite
        prom = self.client.post(f"/v1/studio/qa/promote/{sid}")
        self.assertEqual(prom.status_code, 200)
        self.assertEqual(prom.json()["scenario"]["layer"], "production_derived")

    def test_3_layer_voice_qa_simulator_and_execution_based_65_audit(self) -> None:
        qa = self.client.post("/v1/studio/qa/run", json={})
        self.assertEqual(qa.status_code, 200)
        qdata = qa.json()
        self.assertTrue(qdata["release_gate_passed"], msg=str(qdata["results"]))
        self.assertEqual(qdata["layer_summary"]["regression"]["passed"], qdata["layer_summary"]["regression"]["total"])
        self.assertEqual(qdata["adversarial_pass_rate_pct"], 100.0)

        audit = self.client.get("/v1/studio/ops/audit-65")
        self.assertEqual(audit.status_code, 200)
        adata = audit.json()
        self.assertEqual(adata["audit_mode"], "live_call_graph_execution")
        self.assertTrue(adata["qa_suite_passed"])
        self.assertEqual(adata["wired_live_and_verified"], 59)
        self.assertEqual(adata["missing"], 0)



    def test_natural_non_robotic_fallbacks_and_dynamic_custom_slot(self) -> None:
        sid = "dyn-nat-1"
        self.client.post(f"/v1/sessions/{sid}/consent", json={"granted": True})

        # Three consecutive unclear turns should produce varied, natural human-sounding fallbacks (never identical IVR strings)
        r1 = self.client.post(f"/v1/sessions/{sid}/turn", json={"text": "uhh hmm"}).json()["display_text"]
        r2 = self.client.post(f"/v1/sessions/{sid}/turn", json={"text": "not sure"}).json()["display_text"]
        r3 = self.client.post(f"/v1/sessions/{sid}/turn", json={"text": "still unclear"}).json()["display_text"]
        self.assertEqual(len({r1, r2, r3}), 3)

        # Dynamically add a brand-new required slot via no-code config API -> agent immediately adopts it without code edits
        wf = self.client.get("/v1/studio/config/domains").json()["domains"]["workflow"]
        wf["slots"]["landmark_pincode"] = {
            "kind": "DIGITS",
            "required": True,
            "prompt": "What is the 6-digit pincode for that landmark?",
            "min_confidence": 0.7,
            "depends_on": [],
            "pii": False,
        }
        upd = self.client.put("/v1/studio/config/workflow", json={"config": wf, "reason": "add_custom_pincode"}, headers={"X-Operator-Role": "admin"})
        self.assertEqual(upd.status_code, 200)
        mem = self.client.get(f"/v1/studio/memory/{sid}").json()
        self.assertIn("landmark_pincode", mem["working_memory"]["mission_state_card"]["missing_goals"])

if __name__ == "__main__":
    unittest.main()
