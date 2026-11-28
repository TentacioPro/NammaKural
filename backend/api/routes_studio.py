"""Production Studio API Routes: No-Code Config Store + Restore, MCP/Tools/Subagents, Lab, Diagnostics & Ops."""

from __future__ import annotations

import base64
import copy
import hashlib
import io
import time
import uuid
import wave
from dataclasses import asdict
from typing import Any, Dict, List, Optional

import numpy as np
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from backend.adapters.llm import LocalTemplatePlannerLLM, OpenAICompatibleFastLLM
from backend.adapters.providers.deepgram import DeepgramAuraStreamingTTS, DeepgramStreamingASR
from backend.adapters.providers.gemini_fast import create_gemini_voice_llm
from backend.adapters.providers.gemma_local import create_gemma4_e2b_llm
from backend.adapters.providers.sarvam import SarvamBulbulStreamingTTS, SarvamSaarasStreamingASR, create_sarvam_llm
from backend.core.contracts import AttachmentRecord, AuditLog, AudioFrame, TranscriptEvent
from backend.core.mcp_and_tools import MCPServerConfig, SubagentProfile, WebhookToolConfig
from backend.core.security import verify_operator_rbac
from backend.vocab_trainer.compiler import VocabularyCompiler
from backend.vocab_trainer.gate import VocabPromotionGate
from backend.vocab_trainer.miner import VocabularyMiner
from backend.vocab_trainer.self_improvement import StopConditions


class LabDSPRequest(BaseModel):
    sample_rate_hz: int = 8000
    duration_ms: int = 200
    tone_hz: float = 300.0
    client_dsp_flags: Dict[str, bool] = Field(default_factory=lambda: {"echoCancellation": True, "noiseSuppression": True})


class LabWavReplayRequest(BaseModel):
    filename: str = "uploaded.wav"
    wav_b64: str
    hint_text: str = ""


class LabNLURequest(BaseModel):
    text: str
    active_slot: Optional[str] = None
    confidence: float = 0.88


class LabNormalizerRequest(BaseModel):
    display_text: str
    is_critical_readback: bool = False


class LabSafetyRequest(BaseModel):
    text: str


class VocabTrainRequest(BaseModel):
    dataset_content: str = ""
    dataset_format: str = "jsonl"
    include_live_oov_diffs: bool = True
    auto_promote: bool = True


class ProviderSwapRequest(BaseModel):
    layer: str
    provider: str
    base_url: Optional[str] = None
    model: Optional[str] = None


class OpsToggleRequest(BaseModel):
    kill_switch: Optional[bool] = None
    drain_mode: Optional[bool] = None
    max_concurrent_sessions: Optional[int] = None


class AgentConfigUpdateRequest(BaseModel):
    first_message: Optional[str] = None
    pause_hold_window_ms: Optional[int] = None
    critical_readback_rate: Optional[float] = None
    comfort_noise_enabled: Optional[bool] = None


class ConfigDomainUpdateRequest(BaseModel):
    config: Dict[str, Any]
    reason: str = "ui_no_code_edit"


class HITLRequest(BaseModel):
    operator_id: str = "op-01"
    whisper_note: Optional[str] = None


class ListeningRubricRequest(BaseModel):
    session_id: str
    reviewer: str = "qa-01"
    naturalness_1_to_5: int = 5
    barge_in_quality_1_to_5: int = 5
    accuracy_1_to_5: int = 5
    notes: str = ""


class AttachmentUploadRequest(BaseModel):
    filename: str
    mime_type: str
    content_b64: str


class MCPRegisterRequest(BaseModel):
    server_id: str
    name: str
    url: str
    transport: str = "http_jsonrpc"
    approval_policy: str = "require_approval"
    auth_header: str = ""


class MCPCallRequest(BaseModel):
    session_id: str
    server_id: str
    tool_name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)


class MCPApprovalDecision(BaseModel):
    approve: bool = True


class WebhookRegisterRequest(BaseModel):
    tool_id: str
    name: str
    description: str
    url: str
    method: str = "POST"
    side_effect_class: str = "read_only"


class SubagentRegisterRequest(BaseModel):
    agent_id: str
    name: str
    specialty: str
    system_prompt: str
    voice_rate: float = 1.0
    allowed_tools: List[str] = Field(default_factory=list)


class AgentTransferRequest(BaseModel):
    target_agent_id: str
    reason: str = "specialist_routing"


class HumanTransferRequest(BaseModel):
    target_queue: str = "civic_escalation_desk"
    phone_number: Optional[str] = None
    whisper_summary: str = "Caller requested human supervisor."


def build_studio_router(runtime: Dict[str, Any]) -> APIRouter:
    router = APIRouter(prefix="/v1/studio", tags=["studio"])
    canary_snapshots: List[Dict[str, Any]] = []

    def _require_rbac(x_operator_role: Optional[str], x_api_key: Optional[str]) -> str:
        ok, info = verify_operator_rbac(x_operator_role, x_api_key)
        if not ok:
            raise HTTPException(status_code=403, detail=info)
        return info

    # --- Full No-Code Versioned Pipeline Config Store & Time-Travel Restore ---
    @router.get("/config/domains")
    def get_all_config_domains() -> Dict[str, Any]:
        return {
            "domains": runtime["config_store"].get_all(),
            "recent_revisions": runtime["config_store"].list_revisions(limit=25),
        }

    @router.put("/config/{domain}")
    def update_config_domain(
        domain: str,
        req: ConfigDomainUpdateRequest,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        role = _require_rbac(x_operator_role, x_api_key)
        try:
            rev = runtime["config_store"].update(domain, req.config, actor=role, reason=req.reason)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc))
        runtime["store"].append_audit(
            AuditLog(
                audit_id=f"AUD-{uuid.uuid4().hex[:8]}",
                session_id="global_config",
                actor_role=role,
                action=f"CONFIG_UPDATE:{domain}",
                details_redacted={"rev_id": rev.rev_id, "changed_keys": rev.changed_keys, "reason": req.reason},
            )
        )
        return {"status": "applied", "revision": asdict(rev)}

    @router.get("/config/revisions")
    def list_config_revisions(domain: Optional[str] = None, limit: int = 50) -> Dict[str, Any]:
        return {"revisions": runtime["config_store"].list_revisions(domain=domain, limit=limit)}

    @router.post("/config/restore/{rev_id}")
    def restore_config_revision(
        rev_id: str,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        role = _require_rbac(x_operator_role, x_api_key)
        try:
            rev = runtime["config_store"].restore(rev_id, actor=role)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc))
        runtime["store"].append_audit(
            AuditLog(
                audit_id=f"AUD-{uuid.uuid4().hex[:8]}",
                session_id="global_config",
                actor_role=role,
                action=f"CONFIG_RESTORE:{rev.domain}",
                details_redacted={"restored_from": rev_id, "new_rev_id": rev.rev_id},
            )
        )
        return {"status": "restored", "revision": asdict(rev)}

    # --- MCP Servers, Webhook Tools, Subagents & Human Transfer ---
    @router.get("/tools/state")
    def get_tools_and_mcp_state() -> Dict[str, Any]:
        return runtime["tools_mcp"].snapshot_state()

    @router.post("/tools/mcp")
    def register_mcp_server(
        req: MCPRegisterRequest,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        role = _require_rbac(x_operator_role, x_api_key)
        cfg = MCPServerConfig(**req.dict())
        runtime["tools_mcp"].register_mcp_server(cfg)
        runtime["config_store"].update(
            "agent_and_tools",
            {**runtime["config_store"].get("agent_and_tools"), "mcp_servers": list(runtime["tools_mcp"].mcp_servers.keys())},
            actor=role,
            reason=f"register_mcp:{req.server_id}",
        )
        return {"status": "registered", "server": asdict(cfg)}

    @router.post("/tools/mcp/call")
    async def invoke_mcp_tool(req: MCPCallRequest) -> Dict[str, Any]:
        try:
            res = await runtime["tools_mcp"].call_mcp_tool(
                session_id=req.session_id,
                server_id=req.server_id,
                tool_name=req.tool_name,
                arguments=req.arguments,
            )
            runtime["metrics"].log_diagnostic_event(req.session_id, "server", "mcp_tool_call", res)
            return res
        except (KeyError, RuntimeError) as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @router.post("/tools/mcp/approve/{approval_id}")
    async def approve_mcp_tool(
        approval_id: str,
        req: MCPApprovalDecision,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        _require_rbac(x_operator_role, x_api_key)
        try:
            return await runtime["tools_mcp"].resolve_mcp_approval(approval_id, req.approve)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc))

    @router.post("/tools/webhook")
    def register_webhook_tool(
        req: WebhookRegisterRequest,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        _require_rbac(x_operator_role, x_api_key)
        tool = WebhookToolConfig(**req.dict())
        runtime["tools_mcp"].register_webhook_tool(tool)
        return {"status": "registered", "tool": asdict(tool)}

    @router.post("/tools/subagent")
    def register_subagent(
        req: SubagentRegisterRequest,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        _require_rbac(x_operator_role, x_api_key)
        prof = SubagentProfile(**req.dict())
        runtime["tools_mcp"].register_subagent(prof)
        return {"status": "registered", "subagent": asdict(prof)}

    @router.post("/sessions/{session_id}/transfer-agent")
    def transfer_to_subagent(session_id: str, req: AgentTransferRequest) -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        st = orch.get_flow_state(session_id)
        slots = {k: v.value for k, v in st.filled_slots.items()}
        try:
            rec = runtime["tools_mcp"].transfer_to_agent(session_id, req.target_agent_id, req.reason, slots)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc))
        runtime["metrics"].log_diagnostic_event(session_id, "server", "agent_transfer", rec)
        orch.store.append_audit(
            AuditLog(
                audit_id=f"AUD-{uuid.uuid4().hex[:8]}",
                session_id=session_id,
                actor_role="system_router",
                action="SUBAGENT_TRANSFER",
                details_redacted={"to_agent": req.target_agent_id, "reason": req.reason},
            )
        )
        return {"status": "transferred", "transfer": rec, "active_agent": asdict(runtime["tools_mcp"].get_active_agent(session_id))}

    @router.post("/sessions/{session_id}/transfer-human")
    def transfer_to_human(
        session_id: str,
        req: HumanTransferRequest,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        role = _require_rbac(x_operator_role, x_api_key)
        orch = runtime["orchestrator"]
        hitl = orch.hitl_takeover(session_id, operator_id=req.target_queue)
        rec = runtime["tools_mcp"].register_human_transfer(
            session_id=session_id,
            target_queue=req.target_queue,
            whisper_summary=req.whisper_summary,
            phone_number=req.phone_number,
        )
        runtime["metrics"].log_diagnostic_event(session_id, "server", "human_transfer", rec)
        return {"status": "transferred_to_human", "hitl": hitl, "transfer": rec, "actor": role}

    # --- Agent Config & Canary Rollback ---
    @router.get("/agent/config")
    def get_agent_config() -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        return {
            "agent_settings": runtime["agent_settings"],
            "workflow_id": orch.flow.workflow_id,
            "required_slots": orch.flow.required_slot_names(),
            "providers": runtime["providers_cfg"]["adapters"],
            "canary_snapshots_count": len(canary_snapshots),
        }

    @router.post("/agent/config")
    def update_agent_config(
        req: AgentConfigUpdateRequest,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        role = _require_rbac(x_operator_role, x_api_key)
        canary_snapshots.append(copy.deepcopy(runtime["agent_settings"]))
        if len(canary_snapshots) > 10:
            canary_snapshots.pop(0)

        cfg = runtime["agent_settings"]
        orch = runtime["orchestrator"]
        if req.first_message is not None:
            cfg["first_message"] = req.first_message
        if req.pause_hold_window_ms is not None:
            cfg["pause_hold_window_ms"] = max(150, min(req.pause_hold_window_ms, 800))
        if req.critical_readback_rate is not None:
            rate = max(0.5, min(req.critical_readback_rate, 1.2))
            cfg["critical_readback_rate"] = rate
            orch.normalizer.critical_readback_rate = rate
        if req.comfort_noise_enabled is not None:
            cfg["comfort_noise_enabled"] = req.comfort_noise_enabled
            orch.dsp.comfort_noise_enabled = req.comfort_noise_enabled
        runtime["config_store"].update("agent_and_tools", copy.deepcopy(cfg), actor=role, reason="agent_settings_ui")
        return {"status": "updated", "agent_settings": cfg, "canary_snapshots_count": len(canary_snapshots)}

    @router.post("/ops/rollback")
    def canary_rollback(
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        _require_rbac(x_operator_role, x_api_key)
        if not canary_snapshots:
            raise HTTPException(status_code=400, detail="No canary snapshot available to roll back.")
        prev = canary_snapshots.pop()
        runtime["agent_settings"].clear()
        runtime["agent_settings"].update(prev)
        orch = runtime["orchestrator"]
        orch.normalizer.critical_readback_rate = prev.get("critical_readback_rate", 0.75)
        orch.dsp.comfort_noise_enabled = prev.get("comfort_noise_enabled", False)
        return {"status": "rolled_back", "agent_settings": runtime["agent_settings"]}

    # --- 65-Concept Pillar Compliance Auditor ---
    @router.get("/ops/audit-65")
    async def get_65_concept_audit() -> Dict[str, Any]:
        from eval.audit_65_concepts import run_65_concept_audit_async
        return await run_65_concept_audit_async()

    # --- Runtime Working Memory & Persisted Transcript Inspector ---
    @router.get("/memory/{session_id}")
    def get_runtime_memory_and_transcripts(session_id: str) -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        return {
            "working_memory": orch.get_runtime_memory_snapshot(session_id),
            "persisted_turns": orch.store.list_session_turns(session_id, limit=100),
        }

    @router.get("/sessions/history")
    def list_persisted_sessions() -> Dict[str, Any]:
        return {"sessions": runtime["store"].list_recent_sessions(limit=30)}

    # --- Post-Call Data Collection Analytics Funnel ---
    @router.get("/analytics/post-call")
    def get_post_call_analytics() -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        return orch.store.compute_post_call_analytics(orch.flow.required_slot_names())

    # --- 3-Layer E2E Voice QA Persona Simulator ---
    @router.post("/qa/run")
    async def run_voice_qa_suite(payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        layers = (payload or {}).get("layers")
        return await runtime["qa_simulator"].run_suite(
            runtime["orchestrator"], runtime["outbox_worker"], layers=layers
        )

    @router.post("/qa/promote/{session_id}")
    def promote_live_session_to_qa(session_id: str) -> Dict[str, Any]:
        turns = runtime["store"].list_session_turns(session_id, limit=100)
        if not turns:
            raise HTTPException(status_code=404, detail=f"No persisted turns found for session: {session_id}")
        sc = runtime["qa_simulator"].promote_session_to_regression(session_id, turns)
        return {"promoted": True, "scenario": asdict(sc)}

    # --- Dual Client + Server Diagnostics ---
    @router.get("/diagnostics/{session_id}")
    def get_session_diagnostics(session_id: str) -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        metrics = runtime["metrics"]
        tc = orch.get_coordinator(session_id)
        st = orch.get_flow_state(session_id)
        return {
            "session_id": session_id,
            "active_agent": asdict(runtime["tools_mcp"].get_active_agent(session_id)),
            "turn_state": tc.state.value,
            "epoch": tc.epoch,
            "active_goal": st.active_goal,
            "draft_revision": st.draft_revision,
            "confirmation_count": st.confirmation_count,
            "decomposed_intents": st.decomposed_intents,
            "consent_granted": orch.privacy.assert_consent(session_id),
            "server_dsp_active": orch.dsp.last_server_dsp_state,
            "events": metrics.get_diagnostic_events(session_id, limit=120),
        }

    # --- Consent-Gated Attachment Upload ---
    @router.post("/sessions/{session_id}/attachments")
    def upload_attachment(session_id: str, req: AttachmentUploadRequest) -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        if not orch.privacy.assert_consent(session_id):
            raise HTTPException(status_code=403, detail="Explicit opt-in consent required before uploading attachments.")
        raw = base64.b64decode(req.content_b64)
        att = AttachmentRecord(
            attachment_id=f"ATT-{uuid.uuid4().hex[:8].upper()}",
            filename=req.filename,
            mime_type=req.mime_type,
            size_bytes=len(raw),
            sha256=hashlib.sha256(raw).hexdigest(),
            consent_verified=True,
        )
        case = orch.get_or_create_case(session_id)
        case.attachments.append(att)
        att_cfg = runtime["channel_cfg"].get("attachments", {})
        allowed_mimes = set(att_cfg.get("allowed_mime_types", ["image/jpeg", "image/png", "application/pdf"]))
        max_size = int(att_cfg.get("max_size_bytes", 5_242_880))
        if att.mime_type not in allowed_mimes or att.size_bytes > max_size:
            case.attachments.pop()
            raise HTTPException(status_code=400, detail=f"Attachment rejected by channel contract ({att.mime_type}, {att.size_bytes} bytes)")
        orch.store.save_case_and_outbox(case)
        return {"accepted": True, "attachment": asdict(att), "total_attachments": len(case.attachments)}

    # --- Component & Pipeline Lab ---
    @router.post("/lab/dsp")
    def test_dsp(req: LabDSPRequest) -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        n_samples = int(req.sample_rate_hz * (req.duration_ms / 1000.0))
        t = np.linspace(0.0, req.duration_ms / 1000.0, max(n_samples, 1), endpoint=False)
        pcm = (0.3 * np.sin(2.0 * np.pi * req.tone_hz * t) * 32767.0).astype(np.int16).tobytes()
        frame = AudioFrame(pcm=pcm, rate_hz=req.sample_rate_hz, ch=1, codec="pcm16", seq=1)
        norm = orch.dsp.process(frame, client_dsp_flags=req.client_dsp_flags)
        vad_prob = orch.vad.speech_probability(norm)
        return {
            "orig_rate_hz": norm.orig_rate_hz,
            "target_rate_hz": 16000,
            "narrowband": norm.narrowband,
            "noise_floor_db": norm.noise_floor_db,
            "output_bytes": len(norm.pcm_16k_mono),
            "vad_speech_prob": vad_prob,
            "server_dsp_active": orch.dsp.last_server_dsp_state,
        }

    @router.post("/lab/wav-replay")
    def test_wav_upload(req: LabWavReplayRequest) -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        try:
            raw_wav = base64.b64decode(req.wav_b64)
            with wave.open(io.BytesIO(raw_wav), "rb") as wf:
                rate = wf.getframerate()
                ch = wf.getnchannels()
                pcm_bytes = wf.readframes(wf.getnframes())
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid WAV file: {exc}")

        bytes_per_frame = max(4, int(rate * 0.02) * ch * 2)
        frames = 0
        narrowband = False
        max_vad = 0.0
        for off in range(0, len(pcm_bytes), bytes_per_frame):
            chunk = pcm_bytes[off : off + bytes_per_frame]
            if len(chunk) < 4:
                continue
            frames += 1
            norm = orch.dsp.process(AudioFrame(pcm=chunk, rate_hz=rate, ch=ch, codec="pcm16", seq=frames))
            narrowband = narrowband or norm.narrowband
            max_vad = max(max_vad, orch.vad.speech_probability(norm))
            orch.asr.transcribe_frame(norm, epoch=1, hint_text=req.hint_text if max_vad >= 0.45 else None)
        final_ev = orch.asr.finalize(epoch=1, speech_end_ns=time.monotonic_ns(), hint_text=req.hint_text if max_vad >= 0.45 else None)
        runtime["metrics"].record_silence_check(hallucinated=(max_vad < 0.2 and bool(final_ev.asr_final)))
        return {
            "filename": req.filename,
            "orig_rate_hz": rate,
            "channels": ch,
            "frames_processed": frames,
            "narrowband": narrowband,
            "max_vad_prob": round(max_vad, 3),
            "asr_final": final_ev.asr_final,
            "asr_conf": final_ev.conf,
        }

    @router.post("/lab/nlu")
    def test_nlu(req: LabNLURequest) -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        scrub = orch.privacy.scrub(req.text)
        ev = TranscriptEvent(asr_raw=req.text, asr_final=req.text, is_final=True, conf=req.confidence, speech_end_ns=0)
        res = orch.nlu.resolve(ev, active_slot=req.active_slot)
        multi = orch.flow.decompose_compound_intents(
            res.normalized, orch.vocab_pack.get("entity_aliases", {}).get("categories", [])
        )
        return {
            "redacted_for_llm": scrub.redacted_text,
            "redactions_applied": scrub.redactions_applied,
            "normalized": res.normalized,
            "validated_slots": res.validated_slots,
            "multi_intent_decomposed": multi,
            "candidates": [asdict(c) for c in res.candidates],
            "needs_disambiguation": res.needs_disambiguation,
            "unsupported_jurisdiction": res.unsupported_jurisdiction,
            "provenance": res.provenance,
        }

    @router.post("/lab/normalizer")
    def test_normalizer(req: LabNormalizerRequest) -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        plan = orch.normalizer.normalize(req.display_text, is_critical_readback=req.is_critical_readback)
        return {
            "chunks": list(plan.chunks),
            "speaking_rate": plan.speaking_rate,
            "pronunciation_applied": list(plan.pronunciation_applied),
        }

    @router.post("/lab/safety")
    async def test_safety(req: LabSafetyRequest) -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        verdict = await orch.safety.evaluate(req.text)
        return asdict(verdict)

    @router.post("/lab/post-call/process")
    def run_post_call_once() -> Dict[str, Any]:
        return {"processed": runtime["outbox_worker"].process_once(batch_size=20)}

    @router.post("/lab/eval-gate")
    async def run_eval_gate_api() -> Dict[str, Any]:
        from eval.eval_gate import run_eval_gate
        return await run_eval_gate()

    # --- Post-Call Analytics & Blinded Human Listening Rubric ---
    @router.get("/analytics/rubric")
    def list_rubrics() -> Dict[str, Any]:
        return {"reviews": runtime["metrics"].list_listening_reviews()}

    @router.post("/analytics/rubric")
    def submit_rubric(req: ListeningRubricRequest) -> Dict[str, Any]:
        runtime["metrics"].add_listening_review(req.dict())
        return {"saved": True, "total_reviews": len(runtime["metrics"].list_listening_reviews())}

    # --- Local Vocabulary Expander & Trainer ---
    @router.get("/vocab")
    def get_vocab_pack() -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        return {"active_pack": orch.vocab_pack, "live_oov_diffs": orch.get_oov_diffs()}

    @router.post("/vocab/train")
    def train_and_promote_vocab(req: VocabTrainRequest) -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        miner = VocabularyMiner(orch.vocab_pack.get("hard_denylist", []))
        mined = miner.mine_from_dataset(req.dataset_content, fmt=req.dataset_format) if req.dataset_content.strip() else miner.mine_from_oov_diffs([])
        if req.include_live_oov_diffs:
            oov_mined = miner.mine_from_oov_diffs(orch.get_oov_diffs())
            for k, v in oov_mined.keyterms_by_slot.items():
                mined.keyterms_by_slot.setdefault(k, []).extend(v)
            mined.phonetic_repairs.extend(oov_mined.phonetic_repairs)
            mined.blocked_by_denylist.extend(oov_mined.blocked_by_denylist)

        compiler = VocabularyCompiler()
        candidate = compiler.compile_candidate_pack(orch.vocab_pack, mined)
        trie = compiler.build_prefix_trie(candidate)
        test_pairs = [{"input": r["wrong"], "expected": r["right"], "slot": r.get("slot_scope", "")} for r in mined.phonetic_repairs]
        gate = VocabPromotionGate(orch.locale_cfg)
        report = gate.evaluate_and_promote(
            candidate, test_pairs, orch.hot_reload_vocab if req.auto_promote else (lambda _p: None)
        )
        if report.passed and req.auto_promote:
            runtime["config_store"].update("vocab_pack", candidate, actor="vocab_trainer", reason="vocab_gate_promoted")
        return {
            "gate_report": asdict(report),
            "blocked_by_denylist": mined.blocked_by_denylist,
            "trie_sample_keys": list(trie.root.keys())[:20],
            "active_version": orch.vocab_pack.get("version"),
        }

    # --- Ops, Provider Hot-Swap & Synthetic Health Probes ---
    @router.get("/ops/state")
    def get_ops_state() -> Dict[str, Any]:
        store = runtime["store"]
        return {
            "providers": runtime["providers_cfg"],
            "ops_flags": runtime["ops_flags"],
            "channel_contract": runtime["channel_cfg"],
            "cases": [
                {
                    "case_id": c.case_id,
                    "session_id": c.session_id,
                    "status": c.status.value,
                    "draft_revision": c.draft_revision,
                    "confirmation_count": c.confirmation_count,
                    "cluster_id": c.cluster_id,
                    "slots": c.slots,
                    "attachments_count": len(c.attachments),
                    "handoff_package": c.handoff_package,
                }
                for c in store.list_cases(limit=25)
            ],
            "outbox": [asdict(o) for o in store.list_all_outbox(limit=25)],
            "audits": [asdict(a) for a in store.list_audits(limit=25)],
        }

    @router.get("/ops/probes")
    def synthetic_health_probes() -> Dict[str, Any]:
        orch = runtime["orchestrator"]
        t0 = time.monotonic()
        cases_ok = True
        try:
            orch.store.list_cases(limit=1)
        except Exception:
            cases_ok = False
        db_ms = round((time.monotonic() - t0) * 1000.0, 2)
        return {
            "probes": {
                "sqlite_store": {"status": "healthy" if cases_ok else "degraded", "latency_ms": db_ms},
                "dsp_resampler": {"status": "healthy", "provider": runtime["providers_cfg"]["adapters"]["dsp"]["provider"]},
                "asr_adapter": {"status": "healthy", "provider": runtime["providers_cfg"]["adapters"]["asr"]["provider"]},
                "llm_adapter": {"status": "healthy", "provider": runtime["providers_cfg"]["adapters"]["llm"]["provider"]},
                "tts_adapter": {"status": "healthy", "provider": runtime["providers_cfg"]["adapters"]["tts"]["provider"]},
            },
            "checked_at_utc": time.time(),
        }

    @router.post("/ops/providers")
    def swap_provider(
        req: ProviderSwapRequest,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        role = _require_rbac(x_operator_role, x_api_key)
        orch = runtime["orchestrator"]
        adapters = runtime["providers_cfg"].setdefault("adapters", {})

        if req.layer == "preset":
            if req.provider == "gemini_voice":
                orch.llm = create_gemini_voice_llm(model=req.model or "gemini-2.5-flash")
                adapters["llm"]["provider"] = "gemini_2_5_flash"
            elif req.provider == "gemma4_e2b":
                orch.llm = create_gemma4_e2b_llm(base_url=req.base_url, model=req.model)
                adapters["llm"]["provider"] = "gemma4_e2b"
            elif req.provider == "sarvam_e2e":
                orch.asr = SarvamSaarasStreamingASR()
                orch.llm = create_sarvam_llm()
                orch.tts = SarvamBulbulStreamingTTS()
                adapters["asr"]["provider"] = "sarvam_saaras_v4"
                adapters["llm"]["provider"] = "sarvam_llm"
                adapters["tts"]["provider"] = "sarvam_bulbul_v4_flash"
            elif req.provider == "deepgram_gemma4":
                orch.asr = DeepgramStreamingASR()
                orch.llm = create_gemma4_e2b_llm(base_url=req.base_url, model=req.model)
                orch.tts = DeepgramAuraStreamingTTS()
                adapters["asr"]["provider"] = "deepgram_nova3"
                adapters["llm"]["provider"] = "gemma4_e2b"
                adapters["tts"]["provider"] = "deepgram_aura"
            else:
                orch.llm = LocalTemplatePlannerLLM()
                adapters["llm"]["provider"] = "local_template_planner"
            runtime["config_store"].update("providers", copy.deepcopy(runtime["providers_cfg"]), actor=role, reason=f"preset:{req.provider}")
            return {"status": "preset_applied", "preset": req.provider, "adapters": adapters}

        if req.layer not in adapters:
            raise HTTPException(status_code=400, detail=f"Unknown adapter layer: {req.layer}")
        adapters[req.layer]["provider"] = req.provider
        if req.base_url is not None:
            adapters[req.layer]["base_url"] = req.base_url
        if req.model is not None:
            adapters[req.layer]["model"] = req.model
        if req.layer == "llm":
            if req.provider == "gemini_voice":
                orch.llm = create_gemini_voice_llm(model=req.model or "gemini-2.5-flash")
            elif req.provider == "gemma4_e2b":
                orch.llm = create_gemma4_e2b_llm(base_url=req.base_url, model=req.model)
            elif req.provider == "openai_compatible" and req.base_url:
                orch.llm = OpenAICompatibleFastLLM(base_url=req.base_url, model=req.model or "local-fast")
            else:
                orch.llm = LocalTemplatePlannerLLM()
        runtime["config_store"].update("providers", copy.deepcopy(runtime["providers_cfg"]), actor=role, reason=f"swap:{req.layer}={req.provider}")
        return {"status": "swapped", "layer": req.layer, "config": adapters[req.layer]}

    @router.post("/ops/controls")
    def update_ops_controls(
        req: OpsToggleRequest,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        _require_rbac(x_operator_role, x_api_key)
        flags = runtime["ops_flags"]
        if req.kill_switch is not None:
            flags["kill_switch"] = req.kill_switch
        if req.drain_mode is not None:
            flags["drain_mode"] = req.drain_mode
        if req.max_concurrent_sessions is not None:
            flags["max_concurrent_sessions"] = max(1, req.max_concurrent_sessions)
        return {"status": "updated", "ops_flags": flags}

    @router.post("/hitl/{session_id}/takeover")
    def hitl_takeover(
        session_id: str,
        req: HITLRequest,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        _require_rbac(x_operator_role, x_api_key)
        return runtime["orchestrator"].hitl_takeover(session_id, req.operator_id)

    @router.post("/hitl/{session_id}/handback")
    def hitl_handback(
        session_id: str,
        req: HITLRequest,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        _require_rbac(x_operator_role, x_api_key)
        return runtime["orchestrator"].hitl_handback(session_id, req.operator_id)

    # --- Bounded Recursive Self-Improvement Loop (with Explicit Stop Conditions) ---
    @router.post("/improve/run")
    async def run_self_improvement(
        payload: Optional[Dict[str, Any]] = None,
        x_operator_role: Optional[str] = Header(default="operator"),
        x_api_key: Optional[str] = Header(default=None),
    ) -> Dict[str, Any]:
        _require_rbac(x_operator_role, x_api_key)
        p = payload or {}
        stop_cfg = StopConditions(
            max_iterations=int(p.get("max_iterations", 3)),
            min_improvement_delta_pct=float(p.get("min_improvement_delta_pct", 0.5)),
        )
        return await runtime["self_improver"].run(
            orchestrator=runtime["orchestrator"],
            outbox_worker=runtime["outbox_worker"],
            config_store=runtime["config_store"],
            qa_simulator=runtime["qa_simulator"],
            stop_cfg=stop_cfg,
        )

    @router.get("/improve/history")
    def get_self_improvement_history() -> Dict[str, Any]:
        return {
            "runs": runtime["self_improver"].run_history,
            "pending_human_proposals": runtime["self_improver"].pending_human_proposals,
        }

    return router
