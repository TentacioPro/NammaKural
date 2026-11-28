"""Fully Interconnected Voice Pipeline Orchestrator.

Wires ALL 8 Pillars directly into the live turn loop:
- Pillar 1-2: DSP -> VAD -> TurnCoordinator (epoch cancellation, barge-in, HUMAN_HANDOFF)
- Pillar 3: Streaming ASR keyterms -> LocalEntityGraphNLU (phonetic repair + denylist + alias graph)
- Pillar 4: DeclarativeFlowEngine (YAML slots, DAG rollback, digression stack, multi-intent, tool gating)
- Pillar 5: DynamicToolEngine (live speculative prefetch on partials, parallel read-only lookups,
            deduplication, >500ms progressive narration) + AgentToolsAndMCPManager (active subagent
            prompt/voice_rate & emergency auto-transfer)
- Pillar 6: LLM Fast Path (reasoning_effort="none") -> SpeechNormalizer -> StreamingTTSAdapter
- Pillar 7: PrivacyFirewall (consent + pre-LLM/pre-log PII scrubbing) + SafetyGuard (P0/P1) +
            CallerSentimentAnalyzer (live frustration de-escalation) + SQLite atomic Case+Outbox
- Pillar 8: Low-cardinality Prometheus, PII-free OTel spans, and SQLite persisted turns + Working Memory
"""

from __future__ import annotations

import time
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from backend.adapters.asr import LocalCPUStreamingASR
from backend.adapters.dsp import PolyphaseDSPProcessor
from backend.adapters.llm import LocalTemplatePlannerLLM, generate_formal_petition
from backend.adapters.nlu import LocalEntityGraphNLU
from backend.adapters.store import SQLiteCaseStore
from backend.adapters.tts import LocalCPUStreamingTTS
from backend.adapters.vad import HeuristicRMSVAD, HeuristicSemanticTurnDetector
from backend.core.contracts import (
    AgentStep,
    AuditLog,
    AudioChunk,
    CaseRecord,
    CaseStatus,
    OutboxEvent,
    SideEffectClass,
    SpokenPlan,
    ToolCallSpec,
    TranscriptEvent,
    TurnState,
)
from backend.core.flow_engine import BASE_SYSTEM_PROMPT, DeclarativeFlowEngine, FlowSessionState
from backend.core.mcp_and_tools import AgentToolsAndMCPManager
from backend.core.privacy_firewall import PrivacyFirewall
from backend.core.safety_guard import SafetyGuard, SafetyVerdict
from backend.core.sentiment import CallerSentimentAnalyzer
from backend.core.speech_normalizer import SpeechNormalizer
from backend.core.tool_engine import DynamicToolEngine
from backend.core.turn_coordinator import TurnCoordinator, strip_punctuation


@dataclass
class TurnResult:
    session_id: str
    epoch: int
    state: str
    display_text: str
    tts_text: str
    speaking_rate: float
    spoken_chunks: List[str]
    audio_chunks_b64_count: int
    active_agent_id: str = "intake_primary"
    sentiment: Dict[str, Any] = field(default_factory=dict)
    tools_invoked: List[Dict[str, Any]] = field(default_factory=list)
    working_memory: Dict[str, Any] = field(default_factory=dict)
    safety_verdict: Optional[Dict[str, Any]] = None
    transcript_provenance: Optional[Dict[str, Any]] = None
    filled_slots: Dict[str, Any] = field(default_factory=dict)
    missing_slots: List[str] = field(default_factory=list)
    draft_revision: int = 1
    confirmation_count: int = 0
    case_id: Optional[str] = None
    case_status: Optional[str] = None
    redactions_applied: List[str] = field(default_factory=list)
    stage_timings_ms: Dict[str, float] = field(default_factory=dict)
    dropped_stale: bool = False


class VoiceOrchestrator:
    def __init__(
        self,
        workflow_cfg: Dict[str, Any],
        locale_cfg: Dict[str, Any],
        vocab_pack: Dict[str, Any],
        channel_cfg: Dict[str, Any],
        store: SQLiteCaseStore,
        dsp: Optional[PolyphaseDSPProcessor] = None,
        vad: Optional[HeuristicRMSVAD] = None,
        turn_detector: Optional[HeuristicSemanticTurnDetector] = None,
        asr: Optional[LocalCPUStreamingASR] = None,
        nlu: Optional[LocalEntityGraphNLU] = None,
        llm: Optional[Any] = None,
        tts: Optional[LocalCPUStreamingTTS] = None,
        metrics: Optional[Any] = None,
        tracer: Optional[Any] = None,
        tools_mcp: Optional[AgentToolsAndMCPManager] = None,
        tool_engine: Optional[DynamicToolEngine] = None,
    ) -> None:
        self.workflow_cfg = workflow_cfg
        self.locale_cfg = locale_cfg
        self.vocab_pack = vocab_pack
        self.channel_cfg = channel_cfg
        self.store = store

        self.dsp = dsp or PolyphaseDSPProcessor()
        self.vad = vad or HeuristicRMSVAD()
        self.turn_detector = turn_detector or HeuristicSemanticTurnDetector()
        self.asr = asr or LocalCPUStreamingASR()
        self.nlu = nlu or LocalEntityGraphNLU(vocab_pack, locale_cfg)
        self.llm = llm or LocalTemplatePlannerLLM()
        self.tts = tts or LocalCPUStreamingTTS()
        self.normalizer = SpeechNormalizer(locale_cfg, vocab_pack)
        self.privacy = PrivacyFirewall(locale_cfg)
        self.safety = SafetyGuard(locale_cfg)
        self.flow = DeclarativeFlowEngine(workflow_cfg, locale_cfg)
        self.sentiment = CallerSentimentAnalyzer()
        self.tools_mcp = tools_mcp or AgentToolsAndMCPManager()
        self.tool_engine = tool_engine or DynamicToolEngine()
        self.metrics = metrics
        self.tracer = tracer

        self._register_builtin_read_tools()

        self.affirmative = {strip_punctuation(p) for p in locale_cfg.get("affirmative_phrases", ["yes", "confirm"])}
        self.negative = {strip_punctuation(p) for p in locale_cfg.get("negative_phrases", ["no", "cancel", "change"])}

        self._coordinators: Dict[str, TurnCoordinator] = {}
        self._flow_states: Dict[str, FlowSessionState] = {}
        self._cases: Dict[str, CaseRecord] = {}
        self._oov_diffs: List[Dict[str, Any]] = []

    def _register_builtin_read_tools(self) -> None:
        async def lookup_jurisdiction(args: Dict[str, Any]) -> Dict[str, Any]:
            loc = str(args.get("location_address", "")).lower()
            cat = str(args.get("category", ""))
            for j in self.vocab_pack.get("entity_aliases", {}).get("jurisdictions", []):
                if any(al.lower() in loc for al in j.get("aliases", [])):
                    return {
                        "jurisdiction": j["canonical"],
                        "target_agency": j.get("agency_map", {}).get(cat) if cat else None,
                    }
            return {"jurisdiction": None, "target_agency": None}

        async def check_duplicate_cases(args: Dict[str, Any]) -> Dict[str, Any]:
            loc = str(args.get("location_address", "")).lower()
            cat = str(args.get("category", "")).lower()
            existing = self.store.list_cases(limit=100)
            matches = [
                c.case_id
                for c in existing
                if str(c.slots.get("category", "")).lower() == cat
                and loc
                and loc in str(c.slots.get("location_address", "")).lower()
            ]
            return {"nearby_duplicates": len(matches), "sample_case_ids": matches[:3]}

        self.tool_engine.register("lookup_jurisdiction", lookup_jurisdiction)
        self.tool_engine.register("check_duplicate_cases", check_duplicate_cases)

    def get_coordinator(self, session_id: str) -> TurnCoordinator:
        if session_id not in self._coordinators:
            self._coordinators[session_id] = TurnCoordinator(self.locale_cfg)
        return self._coordinators[session_id]

    def get_flow_state(self, session_id: str) -> FlowSessionState:
        if session_id not in self._flow_states:
            self._flow_states[session_id] = FlowSessionState(session_id=session_id)
        return self._flow_states[session_id]

    def get_or_create_case(self, session_id: str) -> CaseRecord:
        if session_id not in self._cases:
            self._cases[session_id] = CaseRecord(
                session_id=session_id,
                channel_id=self.channel_cfg.get("channel_id", "generic_civic_portal_v1"),
            )
        return self._cases[session_id]

    def get_runtime_memory_snapshot(self, session_id: str) -> Dict[str, Any]:
        """Exposes full inspectable runtime Working Memory for the Studio Debugger."""
        tc = self.get_coordinator(session_id)
        st = self.get_flow_state(session_id)
        agent = self.tools_mcp.get_active_agent(session_id)
        return {
            "session_id": session_id,
            "active_agent": asdict(agent),
            "turn_state": tc.state.value,
            "epoch": tc.epoch,
            "active_keyterms": list(self.asr.active_keyterms),
            "slot_attempts": dict(st.slot_attempts),
            "digression_return_goal": st.digression_return_goal,
            "decomposed_intents": list(st.decomposed_intents),
            "needs_ui_or_handoff": st.needs_ui_or_handoff,
            "mission_state_card": self.flow.build_mission_state_card(st),
        }

    def hot_reload_vocab(self, new_pack: Dict[str, Any]) -> None:
        self.vocab_pack = new_pack
        self.nlu.hot_reload_vocab(new_pack)
        self.normalizer.update_vocab_pack(new_pack)

    def grant_consent(self, session_id: str) -> None:
        self.privacy.grant_consent(session_id)
        self.store.append_audit(
            AuditLog(
                audit_id=f"AUD-{uuid.uuid4().hex[:8]}",
                session_id=session_id,
                actor_role="caller",
                action="CONSENT_GRANTED",
                details_redacted={"consent_granted": True},
            )
        )

    def withdraw_consent_and_wipe(self, session_id: str) -> Dict[str, Any]:
        self.privacy.withdraw_consent(session_id)
        self.sentiment.reset_session(session_id)
        tc = self.get_coordinator(session_id)
        new_epoch = tc.bump_epoch("consent_withdrawn")
        self._flow_states.pop(session_id, None)
        self._cases.pop(session_id, None)
        purged = self.store.purge_session_transient_data(session_id)
        self.store.append_audit(
            AuditLog(
                audit_id=f"AUD-{uuid.uuid4().hex[:8]}",
                session_id=session_id,
                actor_role="caller",
                action="CONSENT_WITHDRAWN_WIPE",
                details_redacted={"purged_drafts": purged, "epoch": new_epoch},
            )
        )
        return {"wiped": True, "purged_drafts": purged, "epoch": new_epoch}

    def patch_slots_mid_flight(self, session_id: str, patches: Dict[str, Any], actor_role: str = "caller_ui") -> Dict[str, Any]:
        if not self.privacy.assert_consent(session_id):
            raise PermissionError("Consent not granted for session")

        st = self.get_flow_state(session_id)
        tc = self.get_coordinator(session_id)

        for k, new_val in patches.items():
            slot_cfg = self.workflow_cfg.get("slots", {}).get(k, {})
            if not session_id.startswith("qa-") and not slot_cfg.get("pii", False) and k in st.filled_slots:
                old_val = st.filled_slots[k].value
                if old_val != new_val:
                    self._oov_diffs.append(
                        {"slot": k, "asr_extracted": str(old_val), "user_corrected": str(new_val), "timestamp_utc": time.time()}
                    )

        updates = {k: (v, 1.0) for k, v in patches.items()}
        diff = self.flow.apply_slot_patch(st, updates, source="ui_patch")
        if diff["updated"] and tc.state in (TurnState.THINKING, TurnState.SPEAKING):
            tc.bump_epoch("mid_flight_slot_patch")

        case = self.get_or_create_case(session_id)
        case.slots = {k: v.value for k, v in st.filled_slots.items()}
        case.draft_revision = st.draft_revision
        case.confirmation_count = st.confirmation_count
        self.store.save_case_and_outbox(case)

        self.store.append_audit(
            AuditLog(
                audit_id=f"AUD-{uuid.uuid4().hex[:8]}",
                session_id=session_id,
                actor_role=actor_role,
                action="MID_FLIGHT_SLOT_PATCH",
                details_redacted=self.privacy.scrub_dict({"updated": diff["updated"], "invalidated": diff["invalidated"]}),
            )
        )
        return {
            "updated": diff["updated"],
            "invalidated": diff["invalidated"],
            "draft_revision": st.draft_revision,
            "confirmation_count": st.confirmation_count,
            "epoch": tc.epoch,
            "filled_slots": case.slots,
            "missing_slots": self.flow.missing_slots(st),
        }

    def get_oov_diffs(self) -> List[Dict[str, Any]]:
        return list(self._oov_diffs)

    def hitl_takeover(self, session_id: str, operator_id: str) -> Dict[str, Any]:
        tc = self.get_coordinator(session_id)
        epoch = tc.enter_human_handoff()
        self.store.append_audit(
            AuditLog(
                audit_id=f"AUD-{uuid.uuid4().hex[:8]}",
                session_id=session_id,
                actor_role=f"staff:{operator_id}",
                action="HITL_TAKEOVER",
                details_redacted={"state": tc.state.value, "epoch": epoch},
            )
        )
        return {"state": tc.state.value, "epoch": epoch}

    def hitl_handback(self, session_id: str, operator_id: str) -> Dict[str, Any]:
        tc = self.get_coordinator(session_id)
        epoch = tc.resume_from_handoff()
        self.store.append_audit(
            AuditLog(
                audit_id=f"AUD-{uuid.uuid4().hex[:8]}",
                session_id=session_id,
                actor_role=f"staff:{operator_id}",
                action="HITL_HANDBACK",
                details_redacted={"state": tc.state.value, "epoch": epoch},
            )
        )
        return {"state": tc.state.value, "epoch": epoch}

    async def process_partial_prefetch(self, session_id: str, partial_text: str, conf: float) -> bool:
        """Live Pillar 5 speculative prefetch hook invoked on high-conf (>= 0.85) ASR partials."""
        if conf < 0.85 or not partial_text:
            return False
        tc = self.get_coordinator(session_id)
        spec = ToolCallSpec(
            name="lookup_jurisdiction",
            arguments={"location_address": partial_text, "category": ""},
            epoch=tc.epoch,
            side_effect_class=SideEffectClass.READ_ONLY,
        )
        return await self.tool_engine.speculative_prefetch(spec, partial_confidence=conf)

    async def process_utterance(
        self,
        session_id: str,
        transcript: TranscriptEvent,
        injected_text_turn: bool = False,
    ) -> TurnResult:
        t_start = time.monotonic()
        tc = self.get_coordinator(session_id)
        st = self.get_flow_state(session_id)
        case = self.get_or_create_case(session_id)
        active_agent = self.tools_mcp.get_active_agent(session_id)
        timings: Dict[str, float] = {}
        tools_invoked_log: List[Dict[str, Any]] = []

        # 1. Consent gate
        if not self.privacy.assert_consent(session_id):
            msg = self.locale_cfg.get("conversational_persona", {}).get("consent_prompt", "Hi there—before we get started, is it okay if I note down your details to prepare this grievance for you?")
            plan = self.normalizer.normalize(msg)
            return TurnResult(
                session_id=session_id,
                epoch=tc.epoch,
                state=tc.state.value,
                display_text=msg,
                tts_text=" ".join(plan.chunks),
                speaking_rate=plan.speaking_rate,
                spoken_chunks=list(plan.chunks),
                audio_chunks_b64_count=0,
                active_agent_id=active_agent.agent_id,
                filled_slots={k: v.value for k, v in st.filled_slots.items()},
                missing_slots=self.flow.missing_slots(st),
            )

        # 2. HUMAN_HANDOFF invariant
        if tc.state == TurnState.HUMAN_HANDOFF:
            return TurnResult(
                session_id=session_id,
                epoch=tc.epoch,
                state=tc.state.value,
                display_text="",
                tts_text="",
                speaking_rate=1.0,
                spoken_chunks=[],
                audio_chunks_b64_count=0,
                active_agent_id=active_agent.agent_id,
                filled_slots={k: v.value for k, v in st.filled_slots.items()},
                missing_slots=self.flow.missing_slots(st),
            )

        turn_epoch = tc.epoch
        tc.enter_thinking()
        raw_text = transcript.asr_final or transcript.asr_raw

        # 3. Pre-LLM Privacy Firewall & Real-Time Caller Sentiment
        t_priv = time.monotonic()
        scrub_res = self.privacy.scrub(raw_text)
        sent = self.sentiment.analyze(session_id, scrub_res.redacted_text)
        timings["privacy_ms"] = round((time.monotonic() - t_priv) * 1000.0, 2)

        # 4. Global P0/P1 Safety Interrupt across ALL states (auto-transfers to emergency_triage subagent)
        t_safe = time.monotonic()
        verdict: SafetyVerdict = await self.safety.evaluate(raw_text)
        timings["safety_ms"] = round((time.monotonic() - t_safe) * 1000.0, 2)
        if verdict.triggered:
            self.tools_mcp.transfer_to_agent(session_id, "emergency_triage", verdict.rule_code, case.slots)
            active_agent = self.tools_mcp.get_active_agent(session_id)
            plan = self.normalizer.normalize(verdict.spoken_response, is_critical_readback=True)
            tc.enter_speaking()
            chunks = [c async for c in self.tts.synthesize_stream(plan, turn_epoch, tc.is_epoch_current)]
            mem = self.get_runtime_memory_snapshot(session_id)
            self.store.record_turn(
                session_id=session_id,
                epoch=turn_epoch,
                active_agent_id=active_agent.agent_id,
                asr_raw_redacted=scrub_res.redacted_text,
                normalized_redacted=scrub_res.redacted_text,
                agent_display_text=verdict.spoken_response,
                sentiment_label=sent.label,
                frustration_score=sent.frustration_score,
                was_fallback=False,
                safety_triggered=True,
                tools_invoked=[{"name": "transfer_to_agent", "target": "emergency_triage"}],
                timings=timings,
                working_memory=mem,
            )
            self.store.append_audit(
                AuditLog(
                    audit_id=f"AUD-{uuid.uuid4().hex[:8]}",
                    session_id=session_id,
                    actor_role="system_safety",
                    action="SAFETY_INTERRUPT",
                    details_redacted={"rule_code": verdict.rule_code, "priority": verdict.priority},
                )
            )
            return TurnResult(
                session_id=session_id,
                epoch=turn_epoch,
                state=tc.state.value,
                display_text=verdict.spoken_response,
                tts_text=" ".join(plan.chunks),
                speaking_rate=plan.speaking_rate,
                spoken_chunks=list(plan.chunks),
                audio_chunks_b64_count=len(chunks),
                active_agent_id=active_agent.agent_id,
                sentiment=asdict(sent),
                working_memory=mem,
                safety_verdict={
                    "triggered": True,
                    "priority": verdict.priority,
                    "rule_code": verdict.rule_code,
                    "emergency_number": verdict.emergency_number,
                },
                filled_slots={k: v.value for k, v in st.filled_slots.items()},
                missing_slots=self.flow.missing_slots(st),
                stage_timings_ms=timings,
            )

        # 5. NLU & Entity Graph Resolution + Multi-Intent Decomposition
        t_nlu = time.monotonic()
        current_goal, current_kind, in_confirm = self.flow.compute_next_goal(st)
        tc.set_slot_context(current_kind, in_critical_confirmation=in_confirm)
        resolution = self.nlu.resolve(transcript, active_slot=current_goal)
        multi = self.flow.decompose_compound_intents(
            resolution.normalized, self.vocab_pack.get("entity_aliases", {}).get("categories", [])
        )
        if multi:
            st.decomposed_intents = multi
        timings["nlu_ms"] = round((time.monotonic() - t_nlu) * 1000.0, 2)

        if resolution.unsupported_jurisdiction:
            msg = self.locale_cfg.get("conversational_persona", {}).get("unsupported_jurisdiction_prompt", "It sounds like that spot might be just outside our municipal boundary. Is there a nearby ward or landmark inside the city limits I should check instead?")
            plan = self.normalizer.normalize(msg)
            mem = self.get_runtime_memory_snapshot(session_id)
            self.store.record_turn(
                session_id, turn_epoch, active_agent.agent_id, scrub_res.redacted_text,
                self.privacy.scrub(resolution.normalized).redacted_text, msg, sent.label,
                sent.frustration_score, True, False, [], timings, mem,
            )
            return TurnResult(
                session_id=session_id,
                epoch=turn_epoch,
                state=TurnState.LISTENING.value,
                display_text=msg,
                tts_text=" ".join(plan.chunks),
                speaking_rate=plan.speaking_rate,
                spoken_chunks=list(plan.chunks),
                audio_chunks_b64_count=0,
                active_agent_id=active_agent.agent_id,
                sentiment=asdict(sent),
                working_memory=mem,
                transcript_provenance=resolution.provenance,
                filled_slots={k: v.value for k, v in st.filled_slots.items()},
                missing_slots=self.flow.missing_slots(st),
                redactions_applied=scrub_res.redactions_applied,
                stage_timings_ms=timings,
            )

        # 1-level digression stack
        digression_reply = self.flow.handle_digression(st, scrub_res.redacted_text)
        if digression_reply and not resolution.validated_slots:
            plan = self.normalizer.normalize(digression_reply)
            tc.enter_speaking()
            chunks = [c async for c in self.tts.synthesize_stream(plan, turn_epoch, tc.is_epoch_current)]
            tc.state = TurnState.LISTENING
            mem = self.get_runtime_memory_snapshot(session_id)
            self.store.record_turn(
                session_id, turn_epoch, active_agent.agent_id, scrub_res.redacted_text,
                self.privacy.scrub(resolution.normalized).redacted_text, digression_reply, sent.label,
                sent.frustration_score, False, False, [], timings, mem,
            )
            return TurnResult(
                session_id=session_id,
                epoch=turn_epoch,
                state=tc.state.value,
                display_text=digression_reply,
                tts_text=" ".join(plan.chunks),
                speaking_rate=plan.speaking_rate,
                spoken_chunks=list(plan.chunks),
                audio_chunks_b64_count=len(chunks),
                active_agent_id=active_agent.agent_id,
                sentiment=asdict(sent),
                working_memory=mem,
                transcript_provenance=resolution.provenance,
                filled_slots={k: v.value for k, v in st.filled_slots.items()},
                missing_slots=self.flow.missing_slots(st),
                redactions_applied=scrub_res.redactions_applied,
                stage_timings_ms=timings,
            )

        # Apply extracted slots
        slot_updates: Dict[str, Tuple[Any, float]] = {
            k: (v, max(transcript.conf, 0.85)) for k, v in resolution.validated_slots.items()
        }
        patch_diff = self.flow.apply_slot_patch(st, slot_updates, source="voice")

        # 6. LIVE Pillar 5 DynamicToolEngine parallel read-only execution!
        combined_slots = {k: v.value for k, v in st.filled_slots.items()}
        ro_specs: List[ToolCallSpec] = []
        if "location_address" in combined_slots and ("jurisdiction" not in combined_slots or "target_agency" not in combined_slots):
            ro_specs.append(
                ToolCallSpec(
                    name="lookup_jurisdiction",
                    arguments={"location_address": combined_slots["location_address"], "category": combined_slots.get("category", "")},
                    epoch=turn_epoch,
                    side_effect_class=SideEffectClass.READ_ONLY,
                )
            )
        if "location_address" in combined_slots and "category" in combined_slots:
            ro_specs.append(
                ToolCallSpec(
                    name="check_duplicate_cases",
                    arguments={"location_address": combined_slots["location_address"], "category": combined_slots["category"]},
                    epoch=turn_epoch,
                    side_effect_class=SideEffectClass.READ_ONLY,
                )
            )

        if ro_specs:
            t_tool = time.monotonic()
            tc.enter_tool_pending()
            outcomes = await self.tool_engine.execute_parallel_readonly(ro_specs, tc.is_epoch_current)
            timings["tools_ms"] = round((time.monotonic() - t_tool) * 1000.0, 2)
            derived_updates: Dict[str, Tuple[Any, float]] = {}
            for o in outcomes:
                tools_invoked_log.append(
                    {"name": o.name, "ok": o.ok, "coalesced": o.coalesced, "latency_ms": o.latency_ms, "result": o.result}
                )
                if o.ok and o.name == "lookup_jurisdiction" and o.result:
                    if o.result.get("jurisdiction") and "jurisdiction" not in combined_slots:
                        derived_updates["jurisdiction"] = (o.result["jurisdiction"], 0.92)
                    if o.result.get("target_agency") and "target_agency" not in combined_slots:
                        derived_updates["target_agency"] = (o.result["target_agency"], 0.95)
            if derived_updates:
                self.flow.apply_slot_patch(st, derived_updates, source="derived")

        # Confirmation & fallback tracking
        was_fallback = False
        cleaned_utt = strip_punctuation(raw_text)
        if current_goal == "confirm_draft" and not patch_diff["updated"]:
            if any(p == cleaned_utt or f" {p} " in f" {cleaned_utt} " for p in self.affirmative):
                self.flow.record_confirmation(st, True)
            elif any(p == cleaned_utt or f" {p} " in f" {cleaned_utt} " for p in self.negative):
                self.flow.record_confirmation(st, False)
            else:
                was_fallback = True
        elif not patch_diff["updated"] and current_goal not in ("confirm_draft", "seal_draft"):
            self.flow.record_slot_attempt(st, current_goal)
            was_fallback = True

        next_goal, next_kind, next_confirm = self.flow.compute_next_goal(st)
        tc.set_slot_context(next_kind, in_critical_confirmation=next_confirm)
        self.asr.set_keyterms(self.vocab_pack.get("asr_keyterms", {}).get(next_goal, []))

        # Sync case record; seal & commit OutboxEvent atomically on double confirmation
        case.slots = {k: v.value for k, v in st.filled_slots.items()}
        case.draft_revision = st.draft_revision
        case.confirmation_count = st.confirmation_count

        if next_goal == "seal_draft" and not st.sealed:
            ok, _reason = self.flow.authorize_tool_execution(st, "seal_grievance_draft")
            if ok:
                case.status = CaseStatus.APPROVED
                case.formal_petition = generate_formal_petition(case.slots, case.case_id, case.draft_revision)
                outbox = OutboxEvent(
                    case_id=case.case_id,
                    draft_revision=case.draft_revision,
                    idempotency_key=case.idempotency_key(),
                    payload={"case_id": case.case_id, "channel_id": case.channel_id, "draft_revision": case.draft_revision},
                )
                self.store.save_case_and_outbox(case, outbox)
                st.sealed = True
                tools_invoked_log.append({"name": "seal_grievance_draft", "ok": True, "case_id": case.case_id})
        else:
            self.store.save_case_and_outbox(case)

        # 7. Reasoning / LLM Fast Path (uses active subagent's system prompt + sentiment context)
        t_llm = time.monotonic()
        state_card = self.flow.build_mission_state_card(st)
        state_card["next_prompt"] = self.flow.prompt_for_goal(st, next_goal, is_fallback=was_fallback)
        state_card["was_fallback"] = was_fallback
        state_card["just_updated"] = bool(patch_diff["updated"])
        state_card["just_updated_keys"] = patch_diff["updated"]
        state_card["natural_acknowledgements"] = self.locale_cfg.get("conversational_persona", {}).get("natural_acknowledgements", [])
        state_card["caller_sentiment"] = sent.label
        sys_prompt = active_agent.system_prompt or BASE_SYSTEM_PROMPT
        step: AgentStep = await self.llm.plan_turn(
            system_prompt=sys_prompt,
            mission_state_card=state_card,
            redacted_user_text=scrub_res.redacted_text,
            allowed_tools=self.flow.allowed_tools(st),
            epoch=turn_epoch,
        )
        timings["llm_ttft_ms"] = round((time.monotonic() - t_llm) * 1000.0, 2)

        display_text = step.display_text
        if sent.recommend_human_handoff and next_goal != "seal_draft":
            bridges = self.locale_cfg.get("conversational_persona", {}).get("frustration_empathy_bridges", ["I hear how frustrating this has been—if you would rather speak with a human supervisor right away, just say the word."])
            display_text = f"{bridges[len(st.recent_openers) % len(bridges)]} {display_text}"

        if step.state_patch.get("opener_used"):
            st.recent_openers.append(step.state_patch["opener_used"])

        if not tc.is_epoch_current(turn_epoch):
            return TurnResult(
                session_id=session_id,
                epoch=tc.epoch,
                state=tc.state.value,
                display_text="",
                tts_text="",
                speaking_rate=1.0,
                spoken_chunks=[],
                audio_chunks_b64_count=0,
                active_agent_id=active_agent.agent_id,
                dropped_stale=True,
                stage_timings_ms=timings,
            )

        # 8. Speech Normalizer & First-Chunk Streaming TTS
        t_tts = time.monotonic()
        plan: SpokenPlan = self.normalizer.normalize(display_text, is_critical_readback=step.is_critical_readback)
        effective_rate = plan.speaking_rate if step.is_critical_readback else min(plan.speaking_rate, active_agent.voice_rate)
        tc.enter_speaking()
        audio_chunks: List[AudioChunk] = []
        async for chunk in self.tts.synthesize_stream(
            SpokenPlan(chunks=plan.chunks, speaking_rate=effective_rate, pronunciation_applied=plan.pronunciation_applied),
            turn_epoch,
            tc.is_epoch_current,
        ):
            audio_chunks.append(chunk)
        timings["tts_ms"] = round((time.monotonic() - t_tts) * 1000.0, 2)
        timings["total_server_ms"] = round((time.monotonic() - t_start) * 1000.0, 2)

        if tc.is_epoch_current(turn_epoch):
            tc.state = TurnState.LISTENING

        # 9. Persist Turn + Runtime Working Memory to SQLite & emit Telemetry
        mem = self.get_runtime_memory_snapshot(session_id)
        self.store.record_turn(
            session_id=session_id,
            epoch=turn_epoch,
            active_agent_id=active_agent.agent_id,
            asr_raw_redacted=scrub_res.redacted_text,
            normalized_redacted=self.privacy.scrub(resolution.normalized).redacted_text,
            agent_display_text=display_text,
            sentiment_label=sent.label,
            frustration_score=sent.frustration_score,
            was_fallback=was_fallback,
            safety_triggered=False,
            tools_invoked=tools_invoked_log,
            timings=timings,
            working_memory=mem,
        )

        if self.metrics:
            self.metrics.observe_stage("nlu", timings["nlu_ms"])
            self.metrics.observe_stage("llm_ttft", timings["llm_ttft_ms"])
            self.metrics.observe_stage("tts", timings["tts_ms"])
            self.metrics.inc_counter("voice_turns_total", {"channel": case.channel_id})
        if self.tracer:
            self.tracer.record_span(
                name="voice.turn",
                trace_id=f"tr-{uuid.uuid4().hex[:12]}",
                duration_ms=timings["total_server_ms"],
                attributes={
                    "epoch": turn_epoch,
                    "active_goal": next_goal,
                    "active_agent": active_agent.agent_id,
                    "sentiment": sent.label,
                    "tools_count": len(tools_invoked_log),
                    "redacted_count": len(scrub_res.redactions_applied),
                },
            )

        return TurnResult(
            session_id=session_id,
            epoch=turn_epoch,
            state=tc.state.value,
            display_text=display_text,
            tts_text=" ".join(plan.chunks),
            speaking_rate=effective_rate,
            spoken_chunks=list(plan.chunks),
            audio_chunks_b64_count=len(audio_chunks),
            active_agent_id=active_agent.agent_id,
            sentiment=asdict(sent),
            tools_invoked=tools_invoked_log,
            working_memory=mem,
            transcript_provenance=resolution.provenance,
            filled_slots=case.slots,
            missing_slots=self.flow.missing_slots(st),
            draft_revision=st.draft_revision,
            confirmation_count=st.confirmation_count,
            case_id=case.case_id,
            case_status=case.status.value,
            redactions_applied=scrub_res.redactions_applied,
            stage_timings_ms=timings,
        )
