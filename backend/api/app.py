"""Main FastAPI Application for Open-Voice-Drafter (ElevenLabs-Protocol WS + Plivo + No-Code Config Store + MCP/Subagents)."""

from __future__ import annotations

import base64
import json
import os
import time
from contextlib import asynccontextmanager
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.adapters.llm import LocalTemplatePlannerLLM, OpenAICompatibleFastLLM
from backend.adapters.providers.plivo import (
    build_plivo_clear_audio_event,
    build_plivo_stream_xml,
    parse_plivo_media_event,
)
from backend.adapters.store import SQLiteCaseStore
from backend.api.routes_studio import build_studio_router
from backend.core.config_store import VersionedConfigStore
from backend.core.contracts import AudioFrame, TranscriptEvent
from backend.core.flow_engine import DeclarativeFlowEngine
from backend.core.mcp_and_tools import AgentToolsAndMCPManager
from backend.core.orchestrator import VoiceOrchestrator
from backend.core.safety_guard import SafetyGuard
from backend.core.security import mint_turn_hmac_credentials
from backend.post_call.outbox_worker import PostCallOutboxWorker
from backend.qa.voice_qa_simulator import VoiceQASimulator
from backend.vocab_trainer.self_improvement import RecursiveSelfImprovementLoop
from backend.telemetry.metrics import MetricsRegistry
from backend.telemetry.tracing import PIIFreeTracer

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
STATIC_STUDIO_HTML = Path(__file__).resolve().parent / "static" / "studio.html"
FRONTEND_DIST_DIR = ROOT_DIR / "frontend" / "dist"


class ConsentRequest(BaseModel):
    granted: bool


class TurnRequest(BaseModel):
    text: str
    confidence: float = 0.92
    injected_text_turn: bool = True


class SlotPatchRequest(BaseModel):
    patches: Dict[str, Any]


class PlaybackTelemetryRequest(BaseModel):
    speech_end_client_monotonic_ms: Optional[float] = None
    first_audio_play_client_monotonic_ms: Optional[float] = None
    injected_text_turn: bool = False


def _load_yaml(rel_path: str) -> Dict[str, Any]:
    path = ROOT_DIR / rel_path
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def create_app(db_path: Optional[str] = None) -> FastAPI:
    providers_cfg = _load_yaml("config/providers.yaml")
    workflow_cfg = _load_yaml(providers_cfg.get("active_workflow", "config/workflows/grievance_v1.yaml"))
    locale_cfg = _load_yaml(providers_cfg.get("active_locale", "config/locales/default_en.yaml"))
    channel_cfg = _load_yaml(providers_cfg.get("active_channel", "config/channels/generic_portal.yaml"))
    vocab_pack = _load_yaml(providers_cfg.get("active_vocab_pack", "config/vocab_packs/v1/pack.yaml"))

    resolved_db = db_path or os.getenv("OVD_SQLITE_PATH") or providers_cfg["adapters"]["store"].get("sqlite_path", "data/open_voice_drafter.db")
    store = SQLiteCaseStore(db_path=resolved_db)
    config_store = VersionedConfigStore(db_path=resolved_db)
    tools_mcp = AgentToolsAndMCPManager()
    qa_simulator = VoiceQASimulator()
    self_improver = RecursiveSelfImprovementLoop()
    metrics = MetricsRegistry()
    tracer = PIIFreeTracer()

    llm_cfg = providers_cfg["adapters"]["llm"]
    llm_base_url = os.getenv("OVD_LLM_BASE_URL", llm_cfg.get("base_url", ""))
    llm_api_key = os.getenv("OVD_LLM_API_KEY", "")
    if llm_base_url:
        llm_adapter = OpenAICompatibleFastLLM(
            base_url=llm_base_url,
            model=os.getenv("OVD_LLM_MODEL", llm_cfg.get("model", "local-fast")),
            api_key=llm_api_key,
            timeout_ms=int(llm_cfg.get("timeout_ms", 4000)),
        )
        detected_tier = "tier1_local_or_tier2_cloud"
    else:
        llm_adapter = LocalTemplatePlannerLLM()
        detected_tier = "tier0_cpu_zero_key"

    orchestrator = VoiceOrchestrator(
        workflow_cfg=workflow_cfg,
        locale_cfg=locale_cfg,
        vocab_pack=vocab_pack,
        channel_cfg=channel_cfg,
        store=store,
        llm=llm_adapter,
        metrics=metrics,
        tracer=tracer,
        tools_mcp=tools_mcp,
    )
    outbox_worker = PostCallOutboxWorker(store=store, channel_cfg=channel_cfg)

    agent_settings = {
        "first_message": "Hello, I can help you draft and route your civic grievance. Please confirm consent to begin.",
        "pause_hold_window_ms": 300,
        "critical_readback_rate": 0.75,
        "comfort_noise_enabled": False,
    }

    runtime: Dict[str, Any] = {
        "providers_cfg": providers_cfg,
        "workflow_cfg": workflow_cfg,
        "locale_cfg": locale_cfg,
        "channel_cfg": channel_cfg,
        "orchestrator": orchestrator,
        "outbox_worker": outbox_worker,
        "store": store,
        "config_store": config_store,
        "tools_mcp": tools_mcp,
        "qa_simulator": qa_simulator,
        "self_improver": self_improver,
        "metrics": metrics,
        "tracer": tracer,
        "detected_tier": detected_tier,
        "active_sessions": set(),
        "agent_settings": agent_settings,
        "ops_flags": {
            "kill_switch": bool(providers_cfg["runtime"].get("kill_switch", False)),
            "drain_mode": bool(providers_cfg["runtime"].get("drain_mode", False)),
            "max_concurrent_sessions": int(providers_cfg["runtime"].get("max_concurrent_sessions", 25)),
        },
    }

    # Wire live hot-reload callbacks for ALL 6 no-code pipeline config domains
    def _apply_providers(cfg: Dict[str, Any]) -> None:
        runtime["providers_cfg"].clear()
        runtime["providers_cfg"].update(cfg)

    def _apply_workflow(cfg: Dict[str, Any]) -> None:
        runtime["workflow_cfg"].clear()
        runtime["workflow_cfg"].update(cfg)
        orchestrator.workflow_cfg = cfg
        orchestrator.flow = DeclarativeFlowEngine(cfg, runtime['locale_cfg'])

    def _apply_locale(cfg: Dict[str, Any]) -> None:
        runtime["locale_cfg"].clear()
        runtime["locale_cfg"].update(cfg)
        orchestrator.locale_cfg = cfg
        orchestrator.safety = SafetyGuard(cfg)
        orchestrator.flow.update_locale(cfg)

    def _apply_channel(cfg: Dict[str, Any]) -> None:
        runtime["channel_cfg"].clear()
        runtime["channel_cfg"].update(cfg)
        orchestrator.channel_cfg = cfg
        outbox_worker.channel_cfg = cfg

    def _apply_agent(cfg: Dict[str, Any]) -> None:
        runtime["agent_settings"].clear()
        runtime["agent_settings"].update(cfg)
        if "critical_readback_rate" in cfg:
            orchestrator.normalizer.critical_readback_rate = float(cfg["critical_readback_rate"])
        if "comfort_noise_enabled" in cfg:
            orchestrator.dsp.comfort_noise_enabled = bool(cfg["comfort_noise_enabled"])

    def _apply_vocab(cfg: Dict[str, Any]) -> None:
        orchestrator.hot_reload_vocab(cfg)

    config_store.register_domain("providers", providers_cfg, _apply_providers)
    config_store.register_domain("workflow", workflow_cfg, _apply_workflow)
    config_store.register_domain("locale", locale_cfg, _apply_locale)
    config_store.register_domain("channel", channel_cfg, _apply_channel)
    config_store.register_domain("agent_and_tools", agent_settings, _apply_agent)
    config_store.register_domain("vocab_pack", vocab_pack, _apply_vocab)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        yield
        tracer.force_flush(timeout_ms=5000)

    app = FastAPI(title="Open-Voice-Drafter Production API", version="2.1.0", lifespan=lifespan)
    app.state.runtime = runtime

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def prometheus_route_middleware(request: Request, call_next):
        response = await call_next(request)
        route = request.scope.get("route")
        route_tpl = route.path if route is not None else "unmatched"
        metrics.inc_counter(
            "ovd_http_requests_total",
            {"route": route_tpl, "method": request.method, "status": str(response.status_code)},
        )
        return response

    app.include_router(build_studio_router(runtime))

    if (FRONTEND_DIST_DIR / "assets").exists():
        app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST_DIR / "assets")), name="frontend-assets")

    @app.get("/", response_class=HTMLResponse)
    def serve_studio_console() -> str:
        dist_index = FRONTEND_DIST_DIR / "index.html"
        if dist_index.exists():
            return dist_index.read_text(encoding="utf-8")
        if STATIC_STUDIO_HTML.exists():
            return STATIC_STUDIO_HTML.read_text(encoding="utf-8")
        return "<h1>Open-Voice-Drafter API Running</h1>"

    @app.get("/health")
    def health() -> Dict[str, Any]:
        return {
            "status": "ok",
            "runtime_tier": runtime["detected_tier"],
            "kill_switch": runtime["ops_flags"]["kill_switch"],
            "drain_mode": runtime["ops_flags"]["drain_mode"],
            "active_sessions": len(runtime["active_sessions"]),
            "vocab_version": orchestrator.vocab_pack.get("version"),
        }

    @app.get("/v1/webrtc/ice-servers")
    def get_ice_servers() -> Dict[str, Any]:
        ttl = int(providers_cfg["adapters"]["transport"].get("turn_hmac_ttl_sec", 300))
        return mint_turn_hmac_credentials(ttl_sec=ttl)

    @app.get("/metrics", response_class=PlainTextResponse)
    def prometheus_metrics() -> str:
        metrics.set_gauge("active_sessions", float(len(runtime["active_sessions"])))
        return metrics.export_prometheus_text()

    @app.post("/v1/telemetry/playback")
    def record_playback_ttfa(req: PlaybackTelemetryRequest) -> Dict[str, Any]:
        try:
            ttfa = metrics.record_client_ttfa(
                speech_end_client_monotonic_ms=req.speech_end_client_monotonic_ms,
                first_audio_play_client_monotonic_ms=req.first_audio_play_client_monotonic_ms,
                injected_text_turn=req.injected_text_turn,
            )
            return {"ttfa_ms": ttfa, "accepted": True}
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.get("/v1/telemetry/summary")
    def telemetry_summary() -> Dict[str, Any]:
        metrics.set_gauge("active_sessions", float(len(runtime["active_sessions"])))
        return {"metrics": metrics.summary(), "recent_spans": tracer.recent_spans(limit=40)}

    @app.post("/v1/sessions/{session_id}/consent")
    def set_consent(session_id: str, req: ConsentRequest) -> Dict[str, Any]:
        metrics.log_diagnostic_event(session_id, "client", "consent_update", {"granted": req.granted})
        if req.granted:
            orchestrator.grant_consent(session_id)
            runtime["active_sessions"].add(session_id)
            return {"session_id": session_id, "consent_granted": True}
        res = orchestrator.withdraw_consent_and_wipe(session_id)
        runtime["active_sessions"].discard(session_id)
        return {"session_id": session_id, "consent_granted": False, **res}

    @app.post("/v1/sessions/{session_id}/turn")
    async def run_turn(session_id: str, req: TurnRequest) -> Dict[str, Any]:
        flags = runtime["ops_flags"]
        if flags["kill_switch"]:
            raise HTTPException(status_code=503, detail="Voice service kill-switch is active.")
        if flags["drain_mode"] and session_id not in runtime["active_sessions"]:
            raise HTTPException(status_code=503, detail="Service is draining new sessions.")
        if len(runtime["active_sessions"]) >= flags["max_concurrent_sessions"] and session_id not in runtime["active_sessions"]:
            raise HTTPException(status_code=429, detail=providers_cfg["runtime"]["overflow_message"])

        metrics.log_diagnostic_event(session_id, "client", "user_message", {"len": len(req.text), "conf": req.confidence})
        ev = TranscriptEvent(
            asr_raw=req.text,
            asr_final=req.text,
            is_final=True,
            conf=req.confidence,
            speech_end_ns=time.monotonic_ns(),
            epoch=orchestrator.get_coordinator(session_id).epoch,
        )
        result = await orchestrator.process_utterance(
            session_id=session_id, transcript=ev, injected_text_turn=req.injected_text_turn
        )
        if result.case_status == "APPROVED":
            outbox_worker.process_once(batch_size=5)
            updated_case = store.get_case(result.case_id) if result.case_id else None
            if updated_case:
                result.case_status = updated_case.status.value

        metrics.log_diagnostic_event(
            session_id,
            "server",
            "agent_response",
            {
                "epoch": result.epoch,
                "state": result.state,
                "timings_ms": result.stage_timings_ms,
                "redactions": result.redactions_applied,
                "case_status": result.case_status,
            },
        )
        return asdict(result)

    @app.patch("/v1/sessions/{session_id}/slots")
    def patch_slots(session_id: str, req: SlotPatchRequest) -> Dict[str, Any]:
        try:
            res = orchestrator.patch_slots_mid_flight(session_id, req.patches)
            metrics.log_diagnostic_event(session_id, "client", "contextual_update", {"updated": res["updated"], "invalidated": res["invalidated"]})
            return res
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc))

    @app.api_route("/v1/telephony/plivo/answer", methods=["GET", "POST"])
    def plivo_answer_xml(request: Request, CallUUID: str = "plivo-call-1") -> Response:
        host = request.headers.get("host", "localhost:8000")
        scheme = "wss" if request.url.scheme == "https" else "ws"
        xml = build_plivo_stream_xml(f"{scheme}://{host}/ws/telephony/plivo/{CallUUID}")
        return Response(content=xml, media_type="application/xml")

    @app.websocket("/ws/telephony/plivo/{session_id}")
    async def plivo_telephony_ws(ws: WebSocket, session_id: str):
        await ws.accept()
        runtime["active_sessions"].add(session_id)
        tc = orchestrator.get_coordinator(session_id)
        seq = 0
        stream_id = session_id
        try:
            while True:
                msg = json.loads(await ws.receive_text())
                if msg.get("event") == "start":
                    stream_id = msg.get("start", {}).get("streamId", session_id)
                elif msg.get("event") == "media":
                    seq += 1
                    frame = parse_plivo_media_event(msg, seq)
                    if frame:
                        norm = orchestrator.dsp.process(frame)
                        prob = orchestrator.vad.speech_probability(norm)
                        tev = tc.on_audio_activity(speech_prob=prob)
                        if tev.action == "commit_barge_in":
                            await ws.send_json(build_plivo_clear_audio_event(stream_id))
                            metrics.record_interruption(false_interruption=False)
                elif msg.get("event") == "stop":
                    break
        except WebSocketDisconnect:
            pass
        finally:
            runtime["active_sessions"].discard(session_id)

    @app.websocket("/ws/voice/{session_id}")
    async def voice_websocket(ws: WebSocket, session_id: str):
        await ws.accept()
        runtime["active_sessions"].add(session_id)
        tc = orchestrator.get_coordinator(session_id)
        try:
            init_meta = {
                "type": "conversation_initiation_metadata",
                "session_id": session_id,
                "active_agent": tools_mcp.get_active_agent(session_id).agent_id,
                "epoch": tc.epoch,
                "state": tc.state.value,
                "agent_output_audio_format": "pcm_16000",
                "user_input_audio_format": "pcm_16000",
                "first_message": runtime["agent_settings"]["first_message"],
            }
            await ws.send_json(init_meta)
            metrics.log_diagnostic_event(session_id, "server", "conversation_initiation_metadata", {"epoch": tc.epoch})

            while True:
                msg = json.loads(await ws.receive_text())
                mtype = msg.get("type")

                if mtype == "ping":
                    await ws.send_json({"type": "pong", "event_id": msg.get("event_id"), "server_ts_ms": round(time.time() * 1000.0, 1)})
                elif mtype == "pong":
                    rtt = float(msg.get("rtt_ms", 0.0))
                    metrics.observe_ws_rtt(rtt)
                    metrics.log_diagnostic_event(session_id, "client", "pong", {"rtt_ms": rtt})
                elif mtype == "user_activity":
                    metrics.log_diagnostic_event(session_id, "client", "user_activity", {"presence": True})
                elif mtype == "contextual_update":
                    patches = msg.get("patches") or {}
                    if patches and orchestrator.privacy.assert_consent(session_id):
                        res = orchestrator.patch_slots_mid_flight(session_id, patches)
                        await ws.send_json({"type": "context_usage", "payload": res})
                elif mtype == "consent":
                    if msg.get("granted"):
                        orchestrator.grant_consent(session_id)
                        await ws.send_json({"type": "consent_ack", "granted": True})
                    else:
                        wipe = orchestrator.withdraw_consent_and_wipe(session_id)
                        await ws.send_json({"type": "interruption", "epoch": wipe["epoch"], "reason": "consent_withdrawn"})
                elif mtype in ("barge_in", "interruption"):
                    new_epoch = tc.bump_epoch("client_barge_in")
                    metrics.record_interruption(false_interruption=False)
                    metrics.log_diagnostic_event(session_id, "client", "barge_in", {"new_epoch": new_epoch})
                    await ws.send_json({"type": "interruption", "epoch": new_epoch, "reason": "client_barge_in"})
                elif mtype in ("audio_frame", "user_audio_chunk"):
                    pcm = base64.b64decode(msg.get("pcm_b64") or msg.get("user_audio_chunk") or "")
                    frame = AudioFrame(
                        pcm=pcm,
                        rate_hz=int(msg.get("rate_hz", 16000)),
                        ch=int(msg.get("ch", 1)),
                        codec="pcm16",
                        seq=int(msg.get("seq", 0)),
                    )
                    norm = orchestrator.dsp.process(frame, client_dsp_flags=msg.get("client_dsp_flags"))
                    prob = orchestrator.vad.speech_probability(norm)
                    tev = tc.on_audio_activity(speech_prob=prob)
                    if tev.action == "commit_barge_in":
                        metrics.record_interruption(false_interruption=False)
                        await ws.send_json({"type": "interruption", "epoch": tev.epoch, "reason": tev.reason})
                    await ws.send_json({"type": "vad_score", "vad_score": prob, "noise_floor_db": norm.noise_floor_db, "state": tev.state.value, "epoch": tev.epoch})
                elif mtype in ("utterance", "user_message"):
                    text = msg.get("text", "")
                    ev = TranscriptEvent(
                        asr_raw=text,
                        asr_final=text,
                        is_final=True,
                        conf=float(msg.get("confidence", 0.92)),
                        speech_end_ns=time.monotonic_ns(),
                        epoch=tc.epoch,
                    )
                    await ws.send_json({"type": "user_transcript", "text": text, "epoch": tc.epoch})
                    res = await orchestrator.process_utterance(session_id, ev, injected_text_turn=bool(msg.get("injected_text_turn", False)))
                    if res.case_status == "APPROVED":
                        outbox_worker.process_once(batch_size=5)
                        updated = store.get_case(res.case_id) if res.case_id else None
                        if updated:
                            res.case_status = updated.status.value

                    if res.safety_verdict and res.safety_verdict.get("triggered"):
                        await ws.send_json({"type": "guardrail_triggered", "verdict": res.safety_verdict, "epoch": res.epoch})

                    await ws.send_json({"type": "agent_response", "payload": asdict(res)})

                    if res.tts_text:
                        plan = orchestrator.normalizer.normalize(res.tts_text, is_critical_readback=(res.speaking_rate < 0.9))
                        async for chunk in orchestrator.tts.synthesize_stream(plan, res.epoch, tc.is_epoch_current):
                            await ws.send_json(
                                {
                                    "type": "audio",
                                    "epoch": chunk.epoch,
                                    "seq": chunk.seq,
                                    "sample_rate_hz": chunk.sample_rate_hz,
                                    "audio_base_64": base64.b64encode(chunk.pcm).decode("ascii"),
                                }
                            )
                elif mtype == "feedback":
                    metrics.log_diagnostic_event(session_id, "client", "feedback", {"score": msg.get("score")})
        except WebSocketDisconnect:
            pass
        finally:
            runtime["active_sessions"].discard(session_id)

    return app


app = create_app()
