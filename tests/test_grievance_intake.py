from uuid import uuid4

from fastapi.testclient import TestClient

from backend import agent_workflow, main
from backend.nlu import analyze_turn


def test_road_flooding_is_distinct_from_a_pipe_leak():
    assert analyze_turn("Navalur roads full-a தண்ணியா நிரம்பி இருக்கு")["service_id"] == "road_flooding"
    assert analyze_turn("Navalur water pipe burst and flooded the road")["service_id"] == "water_pipe"


def test_draft_carries_intent_location_and_route(monkeypatch):
    monkeypatch.setattr(main, "save_conversation_turn", lambda *args, **kwargs: None)
    monkeypatch.setattr(agent_workflow, "log_event", lambda *args, **kwargs: None)
    session = str(uuid4())
    client = TestClient(main.app)
    client.post("/api/dpdp/consent", json={"session_id": session, "consented": True})

    def turn(utterance, **kwargs):
        response = client.post("/api/workflow/turn", json={
            "session_id": session, "llm_mode": "offline", "utterance": utterance, **kwargs,
        })
        assert response.status_code == 200
        return response.json()

    assert turn("water pipe issue")["analysis"]["service_id"] == "water_pipe"
    repaired = turn("இது road-ல இருக்கிற issue தான்.")
    assert repaired["analysis"]["service_id"] == "road_flooding"
    turn("Navalur")
    draft = turn("Alpha City company")["grievance_draft"]
    assert draft["intent"] == "road_flooding"
    assert draft["location"]["area"] == "Navalur"
    assert draft["location"]["landmark"] == "Alpha City company"
    assert not draft["location"]["ward"]
    assert draft["destination"]["id"] == "cm_cell_1100"
    assert draft["status"] == "needs_location"
    rejected = turn("", gps_lat=13.0850, gps_lon=80.2101, gps_accuracy_m=15)
    assert not rejected["grievance_draft"]["location"]["ward"]
    resolved = turn("Actually, Tower Park")
    assert resolved["grievance_draft"]["destination"]["id"] == "gcc_pgrs"
    assert resolved["grievance_draft"]["status"] == "needs_confirmation"
    restored = client.get("/api/workflow/draft", params={"session_id": session})
    assert restored.headers["cache-control"] == "no-store"
    assert restored.json()["grievance_draft"] == resolved["grievance_draft"]
    client.post("/api/dpdp/consent", json={"session_id": session, "consented": False})
    assert client.get("/api/workflow/draft", params={"session_id": session}).json()["grievance_draft"] is None


def test_live_gps_distinguishes_coarse_and_supported_fixes(monkeypatch):
    monkeypatch.setattr(main, "save_conversation_turn", lambda *args, **kwargs: None)
    monkeypatch.setattr(agent_workflow, "log_event", lambda *args, **kwargs: None)
    session = str(uuid4())
    client = TestClient(main.app)
    client.post("/api/dpdp/consent", json={"session_id": session, "consented": True})
    payload = {"session_id": session, "llm_mode": "offline"}
    client.post("/api/workflow/turn", json={**payload, "utterance": "The road is flooded"})
    gps = {**payload, "utterance": "", "gps_lat": 13.0850, "gps_lon": 80.2101}
    coarse = client.post("/api/workflow/turn", json={**gps, "gps_accuracy_m": 800}).json()
    assert coarse["grievance_draft"]["status"] == "needs_location"
    verified = client.post("/api/workflow/turn", json={**gps, "gps_accuracy_m": 20}).json()
    assert verified["grievance_draft"]["location"]["source"] == "gps"
    assert verified["grievance_draft"]["location"]["ward"] == "Ward 103"


def test_generated_claim_of_filing_is_replaced(monkeypatch):
    monkeypatch.setattr(agent_workflow, "chat_backends", lambda mode: iter([{"provider": "sarvam-cloud"}]))
    monkeypatch.setattr(agent_workflow, "_generate_natural_reply", lambda **kwargs: (
        "இதை நான் register பண்றேன்.", "நம்ம team வந்து சரி பண்ணிடுவாங்க.", "mock",
    ))
    monkeypatch.setattr(agent_workflow, "log_event", lambda *args, **kwargs: None)
    text = "Navalur road is flooded"
    result = agent_workflow.run_workflow_turn(text, text, llm_mode="auto")
    assert result["fsm_state"] == "DISAMBIGUATE"
    assert "register" not in result["display_text"]
    assert "team" not in result["tts_text"]
    assert result["grievance_draft"]["submitted"] is False


def test_chennai_water_draft_collects_portal_duration(monkeypatch):
    monkeypatch.setattr(agent_workflow, "log_event", lambda *args, **kwargs: None)
    session = str(uuid4())
    agent_workflow.set_workflow_consent(session, True)
    first = agent_workflow.run_workflow_turn(
        "Tower Park water pipe burst", "", session_id=session,
    )
    draft = first["grievance_draft"]
    assert draft["destination"]["id"] == "cmwssb_gms"
    assert draft["status"] == "needs_details"
    assert "many days" in first["reply"]
    result = agent_workflow.run_workflow_turn("3 நாட்களாக", "", session_id=session)
    assert result["grievance_draft"]["duration_days"] == 3
    assert result["grievance_draft"]["status"] == "needs_confirmation"


def test_demo_review_is_bound_to_the_draft_and_does_not_authorize_filing(monkeypatch):
    monkeypatch.setenv("NK_LOCAL_DEMO", "1")
    monkeypatch.setattr(main, "save_conversation_turn", lambda *args, **kwargs: None)
    monkeypatch.setattr(agent_workflow, "log_event", lambda *args, **kwargs: None)
    client = TestClient(main.app)
    session = str(uuid4())
    client.post("/api/dpdp/consent", json={"session_id": session, "consented": True})
    draft = client.post("/api/workflow/turn", json={
        "session_id": session, "llm_mode": "offline", "utterance": "Tower Park road is flooded",
    }).json()["grievance_draft"]
    otp = client.post("/api/otp/send", json={"phone_masked": "demo"}).json()
    client.post("/api/otp/verify", json={"otp_session_id": otp["otp_session_id"], "code": otp["demo_otp_hint"]})
    body = {"session_id": session, "otp_session_id": otp["otp_session_id"], "mode": "voice_double",
            "spoken_phrase": "Confirm", "complaint_revision": str(draft["revision"]), "turn_id": str(uuid4()),
            "ward": draft["location"]["ward"], "service_id": draft["intent"], "urgency_tier": draft["urgency_tier"]}
    assert client.post("/api/hitl/seal", json={**body, "ward": "Ward 102"}).json()["approved"] is False
    assert client.post("/api/hitl/seal", json=body).json()["pending_confirmation"] is True
    assert client.post("/api/hitl/seal", json=body).json()["duplicate_turn"] is True
    review = client.post("/api/hitl/seal", json={**body, "turn_id": str(uuid4())}).json()
    assert review["approved"] is True
    assert review["handoff_authorized"] is False
    assert client.get("/api/workflow/draft", params={"session_id": session}).json()["grievance_draft"]["status"] == "needs_confirmation"


def test_gcc_pilot_consent_contract_and_hazard(monkeypatch):
    monkeypatch.setattr(main, "save_conversation_turn", lambda *args, **kwargs: None)
    client = TestClient(main.app)
    session = str(uuid4())
    headers = {"X-NK-Session-ID": session}
    consent = {"session_id": session}
    turn = {**consent, "llm_mode": "offline",
            "utterance": "Tower Park Back Side Vth Avenue streetlight is not working for three days"}
    photo = {"file": ("photo.jpg", b"synthetic", "image/jpeg")}
    assert client.post("/api/workflow/turn", json=turn).json()["blocked_reason"]
    assert client.post("/api/attachment/inspect?revision=1", headers=headers, files=photo).status_code == 403
    assert client.post("/api/stt", files={"audio": ("clip.webm", b"synthetic")}, headers=headers).status_code == 403
    client.post("/api/dpdp/consent", json={**consent, "consented": True})
    first = client.post("/api/workflow/turn", json=turn).json()
    assert first["fsm_state"] == "HITL_SEAL"
    assert first["speech_rate"] == 0.75
    assert first["display_text"] != first["tts_text"]
    assert "Ward 103" in first["display_text"]
    draft = first["grievance_draft"]
    revision = draft["revision"]
    assert draft["destination"]["id"] == "gcc_pgrs"
    assert draft["location"]["ward"] == "Ward 103"
    assert draft["summary"] == turn["utterance"]
    assert not draft["submitted"]
    fields = {field["key"]: field for field in draft["gcc"]["fields"]}
    assert fields["category"]["value"] == "Street Light"
    assert fields["subcategory"]["value"] is None
    assert fields["mobile"]["handling"] == "citizen"
    assert client.post(f"/api/attachment/inspect?revision={revision}", headers=headers,
                       files={"file": ("large.jpg", b"x" * 1_000_000, "image/jpeg")}).status_code == 413
    assert client.post(f"/api/attachment/inspect?revision={revision}", headers=headers,
                       files={"file": ("bill.pdf", b"synthetic", "application/pdf")}).status_code == 415
    linked = client.post(f"/api/attachment/inspect?revision={revision}", headers=headers, files=photo).json()["grievance_draft"]
    assert linked["revision"] > revision and linked["gcc"]["attachment"]["bytes"] == 9
    hazard = client.post("/api/workflow/turn", json={**turn, "utterance": "There are sparks from the live wire"}).json()
    assert hazard["fsm_state"] == "ELECTRICAL_SAFETY"
    assert "1912" in hazard["display_text"] and hazard["grievance_draft"] is None
    assert client.get("/api/workflow/draft", params=consent).json()["grievance_draft"] is None
    client.post("/api/dpdp/consent", json={**consent, "consented": False})
    assert client.post("/api/workflow/turn", json=turn).json()["blocked_reason"]


def test_gcc_edit_and_location_correction_invalidate_double_confirmation(monkeypatch):
    monkeypatch.setenv("NK_LOCAL_DEMO", "1")
    monkeypatch.setattr(main, "save_conversation_turn", lambda *args, **kwargs: None)
    client = TestClient(main.app)
    session = str(uuid4())
    turn = {"session_id": session, "llm_mode": "offline", "utterance": "Tower Park streetlight eriyala"}
    client.post("/api/dpdp/consent", json={"session_id": session, "consented": True})
    draft = client.post("/api/workflow/turn", json=turn).json()["grievance_draft"]
    otp = client.post("/api/otp/send", json={}).json()
    client.post("/api/otp/verify", json={"otp_session_id": otp["otp_session_id"], "code": otp["demo_otp_hint"]})

    def confirm(revision, mode="voice_double"):
        return client.post("/api/hitl/seal", json={
            "session_id": session, "otp_session_id": otp["otp_session_id"], "mode": mode, "modal_ok": True,
            "spoken_phrase": "Confirm", "complaint_revision": str(revision), "turn_id": str(uuid4()),
            "ward": draft["location"]["ward"], "service_id": draft["intent"], "urgency_tier": draft["urgency_tier"],
        }).json()

    assert not confirm(draft["revision"], "modal_plus_voice")["approved"]
    assert confirm(draft["revision"])["pending_confirmation"]
    edited = client.patch("/api/workflow/draft", headers={"X-NK-Session-ID": session},
                          json={"revision": draft["revision"], "narrative": "Streetlight out near Tower Park entrance."}).json()["grievance_draft"]
    assert not confirm(draft["revision"])["approved"]
    assert confirm(edited["revision"])["pending_confirmation"]
    assert confirm(edited["revision"])["approved"]
    corrected = client.post("/api/workflow/turn", json={**turn, "utterance": "Actually, Anna Arch"}).json()["grievance_draft"]
    assert corrected["destination"]["id"] == "cm_cell_1100"
    assert corrected["status"] == "needs_location"
    assert not confirm(edited["revision"])["approved"]


def test_required_phone_auth_and_local_demo_are_separate(monkeypatch):
    monkeypatch.delenv("NK_SUPABASE_URL", raising=False)
    monkeypatch.delenv("NK_SUPABASE_PUBLIC_KEY", raising=False)
    monkeypatch.setenv("NK_AUTH_REQUIRED", "1")
    monkeypatch.setenv("NK_LOCAL_DEMO", "1")
    client = TestClient(main.app)
    status = client.get("/api/auth/status").json()
    assert status["required"] and not status["configured"] and not status["local_demo"]
    assert client.post("/api/otp/send", json={}).status_code == 401
    monkeypatch.setenv("NK_AUTH_REQUIRED", "0")
    monkeypatch.setenv("NK_LOCAL_DEMO", "0")
    assert client.post("/api/otp/send", json={}).status_code == 404


def test_civic_role_and_resume_survive_interruption_in_local_demo(monkeypatch):
    monkeypatch.setenv("NK_AUTH_REQUIRED", "0")
    monkeypatch.setenv("NK_SUPABASE_URL", "")
    monkeypatch.setattr(main, "save_conversation_turn", lambda *args, **kwargs: None)
    monkeypatch.setattr(agent_workflow, "chat_backends", lambda mode: (_ for _ in ()).throw(AssertionError("Civic replies are deterministic")))
    client = TestClient(main.app)
    session = str(uuid4())
    client.post("/api/dpdp/consent", json={"session_id": session, "consented": True})

    def turn(text):
        return client.post("/api/workflow/turn", json={
            "session_id": session, "input_mode": "voice", "utterance": text,
        }).json()

    assert "prepare a grievance draft" in turn("What is your job?")["display_text"]
    pending = turn("The public streetlight is not working")["grievance_draft"]
    assert pending["status"] == "needs_location"
    resumed = turn("Continue")["grievance_draft"]
    assert resumed["intent"] == pending["intent"]
    assert resumed["revision"] == pending["revision"]
    assert resumed["status"] == "needs_location"
    draft = turn("Tower Park Back Side")["grievance_draft"]
    assert draft["location"]["ward"] == "Ward 103"
    assert turn("End the call")["action"] == "end_call"
    assert client.get("/api/workflow/draft", params={"session_id": session}).json()["grievance_draft"] == draft
