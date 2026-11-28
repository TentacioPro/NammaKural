# READ-ONLY REFERENCE extracted from a prior build. Port the behavior; never import this file.
# Imports and helpers it relied on are intentionally omitted.

@app.post("/api/stt")
async def transcribe_audio_clip(request: Request, audio: UploadFile = File(...), lang: str = "ta-IN") -> JSONResponse:
    """Optional backend STT endpoint routing recorded WebM/WAV clips to Sarvam Saaras or local whisper-server."""
    session_id = consent_session(request)
    original_draft = get_grievance_draft(session_id) if auth_required() else None
    raw = await audio.read()
    size_kb = round(len(raw) / 1024, 1)
    sarvam_key = _read_env_value("SARVAM_API_KEY")
    if sarvam_key:
        import urllib.request

        boundary = uuid.uuid4().hex
        formats = {"audio/wav": "wav", "audio/x-wav": "wav", "audio/mpeg": "mp3",
                   "audio/mp4": "m4a", "audio/ogg": "ogg", "audio/webm": "webm"}
        mime = (audio.content_type or "").split(";")[0]
        if mime not in formats:
            mime = "audio/webm"
        extension = formats[mime]
        fields = {"model": "saaras:v4", "mode": "codemix"}
        body = "".join(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'
            for name, value in fields.items()
        ).encode("utf-8")
        body += (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="file"; filename="speech.{extension}"\r\n'
            f"Content-Type: {mime}\r\n\r\n"
        ).encode("utf-8") + raw + f"\r\n--{boundary}--\r\n".encode("utf-8")
        try:
            started = time.perf_counter()
            req = urllib.request.Request(
                "https://api.sarvam.ai/speech-to-text",
                data=body,
                headers={
                    "api-subscription-key": sarvam_key,
                    "Content-Type": f"multipart/form-data; boundary={boundary}",
                },
            )
            def transcribe() -> dict:
                with urllib.request.urlopen(req, timeout=10) as response:
                    return json.loads(response.read().decode("utf-8"))

            parsed = await run_in_threadpool(transcribe)
            txt = str(parsed.get("transcript", "")).strip()
            if not has_dpdp_consent(session_id):
                return JSONResponse({"detail": "Processing consent was withdrawn."}, status_code=403)
            if auth_required() and re.fullmatch(r"(?:confirm|உறுதி|urudhi|uruthi)[\s.!?,]*", txt, re.I):
                turn = turn_context.get()
                citizen = current_citizen(request)
                draft = get_grievance_draft(session_id)
                if (citizen and turn and draft and original_draft and draft["status"] == "needs_confirmation"
                        and draft["revision"] == original_draft["revision"]):
                    STORE.set_json(f"spoken-confirm:{citizen}:{turn[1]}",
                                   {"session": session_id, "revision": draft["revision"]}, ttl_sec=90)
            log_event("stt.sarvam_saaras", "Transcribed audio clip", {
                "size_kb": size_kb, "lang": lang,
                "latency_ms": round((time.perf_counter() - started) * 1000, 1),
            })
            return JSONResponse({"ok": True, "provider": "sarvam-saaras", "transcript": txt})
        except Exception as exc:
            log_event("stt.sarvam_error", type(exc).__name__, {"size_kb": size_kb}, level="WARN")

    log_event("stt.clip_received", "Audio clip inspected; set SARVAM_API_KEY or whisper-server for server ASR", {"size_kb": size_kb, "lang": lang}, level="WARN")
    return JSONResponse(
        {
            "ok": False,
            "provider": "browser-fallback",
            "size_kb": size_kb,
            "message": "Server STT key/daemon not set — use ta-IN browser speech.",
        }
    )
