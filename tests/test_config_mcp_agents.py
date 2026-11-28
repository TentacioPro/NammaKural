"""Unit & Integration Tests for Versioned No-Code Config Store, Restore Traceability, MCP/Webhook Tools, Subagent/Human Transfer & 65-Concept Audit."""

import unittest
from fastapi.testclient import TestClient

from backend.api.app import create_app


class TestConfigMCPAndSubagents(unittest.TestCase):
    def setUp(self) -> None:
        self.app = create_app(db_path=":memory:")
        self.client = TestClient(self.app)

    def test_no_code_config_edit_traceability_and_time_travel_restore(self) -> None:
        # 1. Fetch all 6 editable pipeline domains
        r0 = self.client.get("/v1/studio/config/domains")
        self.assertEqual(r0.status_code, 200)
        domains = r0.json()["domains"]
        for d in ("providers", "workflow", "locale", "channel", "agent_and_tools", "vocab_pack"):
            self.assertIn(d, domains)

        # Capture baseline channel revision ID
        revs_before = self.client.get("/v1/studio/config/revisions?domain=channel").json()["revisions"]
        self.assertGreaterEqual(len(revs_before), 1)
        baseline_rev_id = revs_before[0]["rev_id"]

        # 2. Edit channel portal_url live without touching code
        updated_channel = dict(domains["channel"])
        updated_channel["portal_url"] = "https://tn-grievance.gov.in/new"
        r_upd = self.client.put(
            "/v1/studio/config/channel",
            json={"config": updated_channel, "reason": "switch_to_tn_portal"},
            headers={"X-Operator-Role": "admin"},
        )
        self.assertEqual(r_upd.status_code, 200)
        self.assertIn("portal_url", r_upd.json()["revision"]["changed_keys"])

        # Confirm live runtime updated immediately
        live_ch = self.client.get("/v1/studio/config/domains").json()["domains"]["channel"]
        self.assertEqual(live_ch["portal_url"], "https://tn-grievance.gov.in/new")

        # 3. 1-Click Time-Travel Restore back to baseline
        r_res = self.client.post(f"/v1/studio/config/restore/{baseline_rev_id}", headers={"X-Operator-Role": "admin"})
        self.assertEqual(r_res.status_code, 200)
        restored_ch = self.client.get("/v1/studio/config/domains").json()["domains"]["channel"]
        self.assertEqual(restored_ch["portal_url"], "https://civic-portal.example.org/grievances/new")

    def test_mcp_approval_gate_webhook_and_subagent_human_transfer(self) -> None:
        sid = "xfer-sess-1"
        self.client.post(f"/v1/sessions/{sid}/consent", json={"granted": True})

        # Register MCP server with require_approval policy
        r_mcp = self.client.post(
            "/v1/studio/tools/mcp",
            json={"server_id": "civic_mcp", "name": "Civic Portal MCP", "url": "http://localhost:9999/mcp", "approval_policy": "require_approval"},
            headers={"X-Operator-Role": "admin"},
        )
        self.assertEqual(r_mcp.status_code, 200)

        # Calling MCP tool pauses in awaiting_approval
        r_call = self.client.post(
            "/v1/studio/tools/mcp/call",
            json={"session_id": sid, "server_id": "civic_mcp", "tool_name": "lookup_ward", "arguments": {"ward": 12}},
        )
        self.assertEqual(r_call.status_code, 200)
        self.assertEqual(r_call.json()["status"], "awaiting_approval")
        approval_id = r_call.json()["approval_id"]

        # Reject approval cleanly
        r_rej = self.client.post(f"/v1/studio/tools/mcp/approve/{approval_id}", json={"approve": False}, headers={"X-Operator-Role": "admin"})
        self.assertEqual(r_rej.status_code, 200)
        self.assertEqual(r_rej.json()["status"], "rejected")

        # Register webhook tool
        r_wh = self.client.post(
            "/v1/studio/tools/webhook",
            json={"tool_id": "ward_api", "name": "Ward Lookup", "description": "Fetches ward officer", "url": "https://example.org/ward"},
            headers={"X-Operator-Role": "admin"},
        )
        self.assertEqual(r_wh.status_code, 200)

        # Subagent transfer (intake_primary -> status_tracker)
        r_sub = self.client.post(
            f"/v1/studio/sessions/{sid}/transfer-agent",
            json={"target_agent_id": "status_tracker", "reason": "caller_asked_case_status"},
        )
        self.assertEqual(r_sub.status_code, 200)
        self.assertEqual(r_sub.json()["active_agent"]["agent_id"], "status_tracker")

        # Warm Human transfer locks TurnCoordinator in HUMAN_HANDOFF
        r_hum = self.client.post(
            f"/v1/studio/sessions/{sid}/transfer-human",
            json={"target_queue": "supervisor_desk", "whisper_summary": "Urgent water outage"},
            headers={"X-Operator-Role": "operator"},
        )
        self.assertEqual(r_hum.status_code, 200)
        self.assertEqual(r_hum.json()["hitl"]["state"], "HUMAN_HANDOFF")

    def test_gemini_preset_and_65_concept_audit(self) -> None:
        r_gem = self.client.post("/v1/studio/ops/providers", json={"layer": "preset", "provider": "gemini_voice"})
        self.assertEqual(r_gem.status_code, 200)
        self.assertEqual(r_gem.json()["adapters"]["llm"]["provider"], "gemini_2_5_flash")

        audit = self.client.get("/v1/studio/ops/audit-65")
        self.assertEqual(audit.status_code, 200)
        data = audit.json()
        self.assertEqual(data["total_concepts"], 65)
        self.assertEqual(data["missing"], 0)
        self.assertEqual(data["wired_live_and_verified"], 59)


if __name__ == "__main__":
    unittest.main()
