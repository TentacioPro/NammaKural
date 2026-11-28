"""Unit tests for Phase 1 Core Physics (Contracts, TurnCoordinator, PrivacyFirewall, SafetyGuard, FlowEngine, SpeechNormalizer)."""

import asyncio
import unittest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent

from backend.core.contracts import SlotKind, TurnState
from backend.core.flow_engine import DeclarativeFlowEngine, FlowSessionState
from backend.core.privacy_firewall import PrivacyFirewall
from backend.core.safety_guard import SafetyGuard
from backend.core.speech_normalizer import SpeechNormalizer
from backend.core.turn_coordinator import TurnCoordinator


class TestCorePhysics(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.locale_cfg = yaml.safe_load((ROOT / "config/locales/default_en.yaml").read_text())
        cls.workflow_cfg = yaml.safe_load((ROOT / "config/workflows/grievance_v1.yaml").read_text())
        cls.vocab_pack = yaml.safe_load((ROOT / "config/vocab_packs/v1/pack.yaml").read_text())

    def test_turn_coordinator_pause_hold_and_barge_in_epoch(self) -> None:
        tc = TurnCoordinator(self.locale_cfg)
        tc.enter_speaking()
        t0 = 1_000_000_000
        # Cough/transient noise starts hold window without bumping epoch
        ev1 = tc.on_audio_activity(speech_prob=0.8, now_ns=t0)
        self.assertEqual(ev1.action, "pause_hold")
        self.assertEqual(tc.epoch, 1)

        # Noise stops after 150 ms (< 300 ms hold) -> resume_playback, epoch unchanged
        ev2 = tc.on_audio_activity(speech_prob=0.1, now_ns=t0 + 150_000_000)
        self.assertEqual(ev2.action, "resume_playback")
        self.assertEqual(tc.epoch, 1)

        # Sustained speech > 300 ms -> commit_barge_in, epoch bumps
        tc.on_audio_activity(speech_prob=0.9, now_ns=t0 + 500_000_000)
        ev3 = tc.on_audio_activity(speech_prob=0.9, now_ns=t0 + 850_000_000)
        self.assertEqual(ev3.action, "commit_barge_in")
        self.assertEqual(tc.epoch, 2)
        self.assertEqual(tc.state, TurnState.LISTENING)

    def test_backchannel_context_awareness_and_tool_pending_invariant(self) -> None:
        tc = TurnCoordinator(self.locale_cfg)
        # During normal explanation, "Okay." is a non-interrupting backchannel
        tc.set_slot_context(SlotKind.FREE_TEXT, in_critical_confirmation=False)
        self.assertTrue(tc.is_backchannel("Okay."))
        tc.enter_tool_pending()
        ev = tc.on_audio_activity(speech_prob=0.7, partial_text="uh huh.")
        self.assertEqual(tc.state, TurnState.TOOL_PENDING)
        self.assertEqual(ev.reason, "preserved_tool_pending_on_backchannel")

        # During critical confirmation, "Yes." is a BINDING answer, NOT a backchannel
        tc.set_slot_context(SlotKind.YES_NO, in_critical_confirmation=True)
        self.assertFalse(tc.is_backchannel("Yes."))

    def test_human_handoff_blocks_ai_wakeups(self) -> None:
        tc = TurnCoordinator(self.locale_cfg)
        tc.enter_human_handoff()
        ev = tc.on_audio_activity(speech_prob=0.95, partial_text="stop")
        self.assertEqual(tc.state, TurnState.HUMAN_HANDOFF)
        self.assertEqual(ev.reason, "blocked_by_human_handoff")
        tc.resume_from_handoff()
        self.assertEqual(tc.state, TurnState.LISTENING)

    def test_dynamic_slot_endpointing_and_low_conf_cap(self) -> None:
        tc = TurnCoordinator(self.locale_cfg)
        tc.set_slot_context(SlotKind.YES_NO)
        yes_no_ms = tc.effective_hangover_ms()
        tc.set_slot_context(SlotKind.ADDRESS)
        addr_ms = tc.effective_hangover_ms()
        self.assertLess(yes_no_ms, addr_ms)
        self.assertLessEqual(tc.effective_hangover_ms(asr_confidence=0.2, semantic_eot_prob=0.1), 1500)

    def test_privacy_firewall_redaction_and_civic_whitelist(self) -> None:
        fw = PrivacyFirewall(self.locale_cfg)
        # Default consent = False
        self.assertFalse(fw.assert_consent("sess-1"))
        fw.grant_consent("sess-1")
        self.assertTrue(fw.assert_consent("sess-1"))
        fw.withdraw_consent("sess-1")
        self.assertFalse(fw.assert_consent("sess-1"))

        text = "My phone is 9876543210, email test@example.com, OTP is 459120, issue in Ward 12 CASE-AB1234."
        res = fw.scrub(text)
        self.assertIn("[REDACTED_PHONE]", res.redacted_text)
        self.assertIn("[REDACTED_EMAIL]", res.redacted_text)
        self.assertIn("[REDACTED_OTP]", res.redacted_text)
        self.assertIn("Ward 12", res.redacted_text)
        self.assertIn("CASE-AB1234", res.redacted_text)
        self.assertEqual(res.extracted_digits_for_slot, "9876543210")

        # Spoken number words
        spoken = "Call me at nine eight seven six five four three two one zero please"
        res2 = fw.scrub(spoken)
        self.assertIn("[REDACTED_PHONE]", res2.redacted_text)
        self.assertEqual(res2.extracted_digits_for_slot, "9876543210")

    def test_safety_guard_p0_interrupt(self) -> None:
        guard = SafetyGuard(self.locale_cfg)
        verdict = asyncio.run(guard.evaluate("There is a huge gas leak and fire on Main Road"))
        self.assertTrue(verdict.triggered)
        self.assertEqual(verdict.priority, "P0")
        self.assertIn("112", verdict.emergency_number)

    def test_flow_engine_dag_rollback_and_tool_gating(self) -> None:
        fe = DeclarativeFlowEngine(self.workflow_cfg)
        st = FlowSessionState(session_id="s1")

        # Turn-1 over-answering fills multiple slots at once
        fe.apply_slot_patch(st, {
            "caller_name": ("Anita Rao", 0.95),
            "contact_phone": ("9876543210", 0.95),
            "location_address": ("Ward 12 Market Square", 0.90),
            "jurisdiction": ("North Municipal Zone", 0.90),
            "category": ("water_supply", 0.92),
            "target_agency": ("North Water Works Dept", 0.95),
            "issue_description": ("Water pipe leaking for 3 days.", 0.90),
        })
        self.assertEqual(fe.missing_slots(st), [])
        # Mutating tool NOT allowed until 2 confirmations
        self.assertNotIn("seal_grievance_draft", fe.allowed_tools(st))

        fe.record_confirmation(st, True)
        self.assertNotIn("seal_grievance_draft", fe.allowed_tools(st))
        fe.record_confirmation(st, True)
        self.assertIn("seal_grievance_draft", fe.allowed_tools(st))

        # Editing upstream location_address invalidates jurisdiction & target_agency, bumps revision, resets confirmation
        res = fe.apply_slot_patch(st, {"location_address": ("Ward 14 Bus Stand", 0.95)}, source="ui_patch")
        self.assertIn("jurisdiction", res["invalidated"])
        self.assertIn("target_agency", res["invalidated"])
        self.assertEqual(st.draft_revision, 2)
        self.assertEqual(st.confirmation_count, 0)
        # Unaffected slots preserved!
        self.assertEqual(st.filled_slots["caller_name"].value, "Anita Rao")
        self.assertEqual(st.filled_slots["contact_phone"].value, "9876543210")
        self.assertNotIn("seal_grievance_draft", fe.allowed_tools(st))

    def test_speech_normalizer_split_and_pacing(self) -> None:
        norm = SpeechNormalizer(self.locale_cfg, self.vocab_pack)
        plan = norm.normalize("**Confirmed!** Your OTP for Ward 12 is 9876543210.", is_critical_readback=True)
        self.assertEqual(plan.speaking_rate, 0.75)
        joined = " ".join(plan.chunks)
        self.assertNotIn("**", joined)
        self.assertIn("O T P", joined)
        self.assertIn("Ward twelve", joined)
        self.assertGreaterEqual(len(plan.chunks), 2)


if __name__ == "__main__":
    unittest.main()
