import React, { useEffect, useRef, useState } from "react";
import { apiRequest } from "../api";
import { BoltIcon, MicIcon } from "../components/Icons";
import { KineticCaptions } from "../components/KineticCaptions";
import { VoiceOrb, VoiceVisualState } from "../components/VoiceOrb";

interface LivePlaygroundProps {
  sessionId: string;
}

interface ChatItem {
  role: "user" | "agent" | "alert";
  text: string;
  meta?: string;
}

interface ProtoEvent {
  side: "client" | "server";
  type: string;
  summary: string;
}

const SLOT_KEYS = [
  "caller_name",
  "contact_phone",
  "location_address",
  "jurisdiction",
  "category",
  "target_agency",
  "issue_description",
] as const;

export function LivePlayground({ sessionId }: LivePlaygroundProps) {
  const [wsConnected, setWsConnected] = useState(false);
  const [voiceState, setVoiceState] = useState<VoiceVisualState>("LISTENING");
  const [epoch, setEpoch] = useState(1);
  const [vadScore, setVadScore] = useState(0);
  const [rttMs, setRttMs] = useState<number | null>(null);
  const [lastTtfaMs, setLastTtfaMs] = useState<number | null>(null);
  const [lastFlushMs, setLastFlushMs] = useState(0);
  const [dspFlags, setDspFlags] = useState("echo=true, ns=true, agc=true");
  const [utterance, setUtterance] = useState("");
  const [messages, setMessages] = useState<ChatItem[]>([]);
  const [caption, setCaption] = useState<{ speaker: "user" | "agent" | "system"; text: string; rate: number }>({
    speaker: "agent",
    text: "Grant consent and start speaking or typing to test live grievance intake.",
    rate: 1.0,
  });
  const [events, setEvents] = useState<ProtoEvent[]>([]);
  const [slots, setSlots] = useState<Record<string, string>>({});
  const [draftRev, setDraftRev] = useState(1);
  const [confCount, setConfCount] = useState(0);
  const [caseStatus, setCaseStatus] = useState("DRAFT");
  const [micActive, setMicActive] = useState(false);

  const wsRef = useRef<WebSocket | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const activeSourcesRef = useRef<AudioBufferSourceNode[]>([]);
  const waveCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const micStreamRef = useRef<MediaStream | null>(null);
  const turnStartRef = useRef<number>(0);
  const pingSentRef = useRef<number>(0);
  const epochRef = useRef<number>(1);

  const pushEvent = (side: "client" | "server", type: string, payload: unknown) => {
    setEvents((prev) => [...prev.slice(-60), { side, type, summary: JSON.stringify(payload).slice(0, 140) }]);
  };

  const drawWave = (samples: Float32Array, color: string) => {
    const canvas = waveCanvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.fillStyle = "#05070c";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.7;
    ctx.beginPath();
    const step = Math.max(1, Math.floor(samples.length / canvas.width));
    for (let x = 0; x < canvas.width; x++) {
      const y = (0.5 - (samples[x * step] || 0) * 0.45) * canvas.height;
      if (x === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
  };

  const ensureAudioCtx = () => {
    if (!audioCtxRef.current) {
      const Ctx = window.AudioContext || (window as any).webkitAudioContext;
      audioCtxRef.current = new Ctx({ sampleRate: 16000 });
    }
    if (audioCtxRef.current.state === "suspended") audioCtxRef.current.resume();
    return audioCtxRef.current;
  };

  const flushPlayback = (reason: string) => {
    const t0 = performance.now();
    activeSourcesRef.current.forEach((s) => {
      try {
        s.stop();
      } catch {}
    });
    activeSourcesRef.current = [];
    setLastFlushMs(Number((performance.now() - t0).toFixed(2)));
    setVoiceState("BARGE_IN");
    pushEvent("client", "playback_flush", { reason });
    setTimeout(() => setVoiceState("LISTENING"), 420);
  };

  const playPcmChunk = (b64: string, sampleRate: number, chunkEpoch: number) => {
    if (chunkEpoch < epochRef.current) return;
    const ctx = ensureAudioCtx();
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    const i16 = new Int16Array(bytes.buffer);
    const buf = ctx.createBuffer(1, i16.length, sampleRate);
    const ch = buf.getChannelData(0);
    for (let i = 0; i < i16.length; i++) ch[i] = i16[i] / 32768.0;
    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.connect(ctx.destination);
    activeSourcesRef.current.push(src);
    setVoiceState("SPEAKING");
    drawWave(ch, "#34d399");
    src.onended = () => {
      activeSourcesRef.current = activeSourcesRef.current.filter((s) => s !== src);
      if (activeSourcesRef.current.length === 0) setVoiceState("LISTENING");
    };
    src.start();
  };

  const connectWS = () => {
    if (wsRef.current) wsRef.current.close();
    const proto = window.location.protocol === "https:" ? "wss" : "ws";
    const sock = new WebSocket(`${proto}://${window.location.host}/ws/voice/${encodeURIComponent(sessionId)}`);
    wsRef.current = sock;
    sock.onopen = () => {
      setWsConnected(true);
      pingSentRef.current = performance.now();
      sock.send(JSON.stringify({ type: "ping", event_id: Date.now() }));
    };
    sock.onclose = () => setWsConnected(false);
    sock.onmessage = async (ev) => {
      const msg = JSON.parse(ev.data);
      pushEvent("server", msg.type, msg.type === "audio" ? { seq: msg.seq, epoch: msg.epoch } : msg);
      if (msg.type === "conversation_initiation_metadata") {
        epochRef.current = msg.epoch;
        setEpoch(msg.epoch);
      } else if (msg.type === "pong") {
        const rtt = Number((performance.now() - pingSentRef.current).toFixed(1));
        setRttMs(rtt);
        sock.send(JSON.stringify({ type: "pong", rtt_ms: rtt }));
      } else if (msg.type === "vad_score") {
        setVadScore(msg.vad_score || 0);
      } else if (msg.type === "interruption") {
        epochRef.current = msg.epoch;
        setEpoch(msg.epoch);
        flushPlayback(msg.reason || "server_interruption");
      } else if (msg.type === "guardrail_triggered") {
        setMessages((prev) => [...prev, { role: "alert", text: `SAFETY ${msg.verdict.priority}: ${msg.verdict.emergency_number}` }]);
      } else if (msg.type === "agent_response") {
        const d = msg.payload;
        epochRef.current = d.epoch;
        setEpoch(d.epoch);
        if (d.display_text) {
          setMessages((prev) => [
            ...prev,
            {
              role: "agent",
              text: d.display_text,
              meta: `Rate ${d.speaking_rate}x · Redactions: ${(d.redactions_applied || []).join(",") || "none"} · ${(d.stage_timings_ms || {}).total_server_ms || 0}ms`,
            },
          ]);
          setCaption({ speaker: "agent", text: d.display_text, rate: d.speaking_rate || 1.0 });
        }
        setSlots(d.filled_slots || {});
        setDraftRev(d.draft_revision || 1);
        setConfCount(d.confirmation_count || 0);
        if (d.case_status) setCaseStatus(d.case_status);
      } else if (msg.type === "audio") {
        if (turnStartRef.current > 0) {
          const t1 = performance.now();
          const ttfa = Number((t1 - turnStartRef.current).toFixed(1));
          setLastTtfaMs(ttfa);
          await apiRequest("/v1/telemetry/playback", "POST", {
            speech_end_client_monotonic_ms: turnStartRef.current,
            first_audio_play_client_monotonic_ms: t1,
            injected_text_turn: false,
          });
          turnStartRef.current = 0;
        }
        playPcmChunk(msg.audio_base_64, msg.sample_rate_hz || 16000, msg.epoch);
      }
    };
  };

  useEffect(() => {
    connectWS();
    return () => wsRef.current?.close();
  }, [sessionId]);

  const sendTurn = async () => {
    const text = utterance.trim();
    if (!text) return;
    ensureAudioCtx();
    setMessages((prev) => [...prev, { role: "user", text }]);
    setCaption({ speaker: "user", text, rate: 1.0 });
    setUtterance("");
    setVoiceState("THINKING");
    turnStartRef.current = performance.now();
    if (wsRef.current && wsRef.current.readyState === 1) {
      wsRef.current.send(JSON.stringify({ type: "user_message", text, confidence: 0.92, injected_text_turn: false }));
      pushEvent("client", "user_message", { len: text.length });
    } else {
      const r = await apiRequest(`/v1/sessions/${encodeURIComponent(sessionId)}/turn`, "POST", {
        text,
        confidence: 0.92,
        injected_text_turn: false,
      });
      if (r.ok) {
        const d = r.data;
        setMessages((prev) => [...prev, { role: "agent", text: d.display_text }]);
        setSlots(d.filled_slots || {});
        setDraftRev(d.draft_revision || 1);
        setConfCount(d.confirmation_count || 0);
        if (d.case_status) setCaseStatus(d.case_status);
      }
      setVoiceState("LISTENING");
    }
  };

  const toggleMic = async () => {
    if (micStreamRef.current) {
      micStreamRef.current.getTracks().forEach((t) => t.stop());
      micStreamRef.current = null;
      setMicActive(false);
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
      });
      micStreamRef.current = stream;
      const st = stream.getAudioTracks()[0].getSettings();
      setDspFlags(`echo=${!!st.echoCancellation}, ns=${!!st.noiseSuppression}, agc=${!!st.autoGainControl}`);
      const ctx = ensureAudioCtx();
      const src = ctx.createMediaStreamSource(stream);
      const proc = ctx.createScriptProcessor(2048, 1, 1);
      let seq = 0;
      proc.onaudioprocess = (e) => {
        const ch = e.inputBuffer.getChannelData(0);
        drawWave(ch, "#38bdf8");
        if (wsRef.current && wsRef.current.readyState === 1) {
          const i16 = new Int16Array(ch.length);
          for (let i = 0; i < ch.length; i++) i16[i] = Math.max(-32768, Math.min(32767, ch[i] * 32767));
          const b64 = btoa(String.fromCharCode(...new Uint8Array(i16.buffer)));
          wsRef.current.send(
            JSON.stringify({
              type: "user_audio_chunk",
              pcm_b64: b64,
              rate_hz: ctx.sampleRate,
              ch: 1,
              seq: ++seq,
              client_dsp_flags: {
                echoCancellation: !!st.echoCancellation,
                noiseSuppression: !!st.noiseSuppression,
                autoGainControl: !!st.autoGainControl,
              },
            })
          );
        }
      };
      src.connect(proc);
      proc.connect(ctx.destination);
      setMicActive(true);
    } catch (err: any) {
      setMessages((prev) => [...prev, { role: "alert", text: `Mic error: ${err?.message || err}` }]);
    }
  };

  const patchSlots = async () => {
    const r = await apiRequest(`/v1/sessions/${encodeURIComponent(sessionId)}/slots`, "PATCH", { patches: slots });
    if (r.ok) {
      setDraftRev(r.data.draft_revision);
      setConfCount(r.data.confirmation_count);
      setMessages((prev) => [
        ...prev,
        { role: "agent", text: `Mid-flight patch synced. Invalidated: ${(r.data.invalidated || []).join(", ") || "none"}` },
      ]);
    }
  };

  const hitl = async (action: "takeover" | "handback") => {
    const r = await apiRequest(`/v1/studio/hitl/${encodeURIComponent(sessionId)}/${action}`, "POST", { operator_id: "staff-01" });
    if (r.ok) {
      setVoiceState(action === "takeover" ? "HUMAN_HANDOFF" : "LISTENING");
      setEpoch(r.data.epoch);
    }
  };

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Primary Clutter-Free Voice Canvas */}
        <div className="lg:col-span-7 studio-card p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <VoiceOrb state={voiceState} vadScore={vadScore} epoch={epoch} />
            <div className="flex items-center gap-2">
              <span className={`text-xs font-mono px-2.5 py-1 rounded-full border ${wsConnected ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/35" : "bg-amber-500/15 text-amber-300 border-amber-500/35"}`}>
                {wsConnected ? `WS Live · RTT ${rttMs ?? "--"}ms` : "WS Offline"}
              </span>
              <button className="studio-btn studio-btn-danger" onClick={() => { flushPlayback("manual_barge"); wsRef.current?.send(JSON.stringify({ type: "barge_in" })); }}>
                <BoltIcon /> Barge-In Flush
              </button>
            </div>
          </div>

          <canvas ref={waveCanvasRef} width={640} height={60} className="w-full h-[60px] rounded-xl border border-slate-800 bg-slate-950" />

          <KineticCaptions speaker={caption.speaker} text={caption.text} speakingRate={caption.rate} />

          <div aria-live="polite" className="rounded-xl bg-slate-950 border border-slate-800/80 p-3 h-52 overflow-y-auto space-y-2">
            {messages.map((m, i) => (
              <div key={i} className={`px-3 py-2 rounded-lg text-sm border-l-2 ${m.role === "user" ? "bg-sky-500/10 border-sky-400" : m.role === "alert" ? "bg-rose-500/15 border-rose-400" : "bg-emerald-500/10 border-emerald-400"}`}>
                <span className="text-[10px] font-mono uppercase tracking-wider text-slate-400 block">{m.role}</span>
                <span className="text-slate-100">{m.text}</span>
                {m.meta && <span className="block text-[11px] font-mono text-slate-400 mt-0.5">{m.meta}</span>}
              </div>
            ))}
          </div>

          <div className="flex flex-wrap gap-2">
            <input
              className="studio-input flex-1 min-w-[240px]"
              value={utterance}
              onChange={(e) => setUtterance(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && sendTurn()}
              placeholder="Speak or type utterance (e.g. My name is Priya Nair, phone 9876543210, leaking pipe in Ward 12 Market Square...)"
              aria-label="Utterance input"
            />
            <button className="studio-btn studio-btn-primary" onClick={sendTurn}>Send Turn</button>
            <button className="studio-btn" onClick={toggleMic}><MicIcon /> {micActive ? "Stop Mic" : "Live Mic"}</button>
            <button className="studio-btn" onClick={() => hitl("takeover")}>HITL Takeover</button>
            <button className="studio-btn" onClick={() => hitl("handback")}>Handback</button>
          </div>
        </div>

        {/* Live Slot & Grievance Draft Card */}
        <div className="lg:col-span-5 studio-card p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-100">Live Grievance Draft (Mid-Flight Patch)</h3>
            <span className="text-xs font-mono px-2.5 py-0.5 rounded-full bg-amber-500/15 text-amber-300 border border-amber-500/35">
              Rev {draftRev} · Conf {confCount}/2 · {caseStatus}
            </span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            {SLOT_KEYS.filter((k) => k !== "issue_description").map((key) => (
              <div key={key}>
                <label className="text-[11px] font-medium uppercase tracking-wider text-slate-400 block mb-1">
                  {key.replace("_", " ")}
                </label>
                <input
                  className="studio-input"
                  value={slots[key] || ""}
                  onChange={(e) => setSlots((prev) => ({ ...prev, [key]: e.target.value }))}
                />
              </div>
            ))}
          </div>
          <div>
            <label className="text-[11px] font-medium uppercase tracking-wider text-slate-400 block mb-1">Issue Description</label>
            <textarea
              className="studio-input min-h-[76px]"
              value={slots.issue_description || ""}
              onChange={(e) => setSlots((prev) => ({ ...prev, issue_description: e.target.value }))}
            />
          </div>
          <button className="studio-btn studio-btn-primary w-full" onClick={patchSlots}>
            Sync Mid-Flight Slot Patch
          </button>
        </div>
      </div>

      {/* Dual Client + Server Diagnostics */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-5 studio-card p-4 space-y-2">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">Client-Side Runtime Diagnostics</h3>
          <div className="text-xs space-y-1.5 font-mono">
            <div className="flex justify-between py-1 border-b border-slate-800/70"><span className="text-slate-400">Client Monotonic TTFA</span><span className="text-emerald-300">{lastTtfaMs ?? "--"} ms</span></div>
            <div className="flex justify-between py-1 border-b border-slate-800/70"><span className="text-slate-400">WebSocket RTT</span><span className="text-sky-300">{rttMs ?? "--"} ms</span></div>
            <div className="flex justify-between py-1 border-b border-slate-800/70"><span className="text-slate-400">Last Audio Flush</span><span className="text-amber-300">{lastFlushMs} ms</span></div>
            <div className="flex justify-between py-1"><span className="text-slate-400">Browser DSP Flags</span><span className="text-slate-200">{dspFlags}</span></div>
          </div>
        </div>
        <div className="lg:col-span-7 studio-card p-4">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">Server &harr; Client Protocol Stream</h3>
            <button className="text-xs text-slate-400 hover:text-sky-400" onClick={() => setEvents([])}>Clear</button>
          </div>
          <div className="bg-slate-950 border border-slate-800 rounded-lg p-2.5 h-36 overflow-y-auto font-mono text-[11px] space-y-1">
            {events.map((e, idx) => (
              <div key={idx} className="truncate">
                <span className={`px-1.5 py-0.5 rounded mr-1.5 text-[10px] font-bold ${e.side === "client" ? "bg-sky-500/20 text-sky-300" : "bg-violet-500/20 text-violet-300"}`}>
                  {e.side.toUpperCase()}
                </span>
                <span className="text-slate-200 font-semibold mr-1.5">{e.type}</span>
                <span className="text-slate-400">{e.summary}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
