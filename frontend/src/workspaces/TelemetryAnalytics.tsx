import React, { useEffect, useRef, useState } from "react";
import { apiRequest } from "../api";

interface TelemetryAnalyticsProps {
  sessionId: string;
}

export function TelemetryAnalytics({ sessionId }: TelemetryAnalyticsProps) {
  const [summary, setSummary] = useState<any>(null);
  const [promText, setPromText] = useState("");
  const [reviews, setReviews] = useState<any[]>([]);
  const [postCall, setPostCall] = useState<any>(null);
  const [memSnap, setMemSnap] = useState<any>(null);
  const [notes, setNotes] = useState("");
  const ttfaCanvasRef = useRef<HTMLCanvasElement | null>(null);

  const refresh = async () => {
    const [s, p, r, pc, mem] = await Promise.all([
      apiRequest("/v1/telemetry/summary"),
      apiRequest("/metrics"),
      apiRequest("/v1/studio/analytics/rubric"),
      apiRequest("/v1/studio/analytics/post-call"),
      apiRequest(`/v1/studio/memory/${encodeURIComponent(sessionId)}`),
    ]);
    if (pc.ok) setPostCall(pc.data);
    if (mem.ok) setMemSnap(mem.data);
    if (s.ok) {
      setSummary(s.data);
      drawTtfa(s.data.metrics?.ttfa_series || []);
    }
    if (p.ok) setPromText(typeof p.data === "string" ? p.data : JSON.stringify(p.data));
    if (r.ok) setReviews(r.data.reviews || []);
  };

  const drawTtfa = (series: Array<{ ttfa_ms: number }>) => {
    const c = ttfaCanvasRef.current;
    if (!c) return;
    const ctx = c.getContext("2d");
    if (!ctx) return;
    ctx.fillStyle = "#05070c";
    ctx.fillRect(0, 0, c.width, c.height);
    const maxVal = Math.max(600, ...series.map((p) => p.ttfa_ms), 100);
    const slaY = c.height - 20 - (500 / maxVal) * (c.height - 40);
    ctx.strokeStyle = "rgba(251,113,133,0.65)";
    ctx.setLineDash([5, 4]);
    ctx.beginPath();
    ctx.moveTo(24, slaY);
    ctx.lineTo(c.width - 12, slaY);
    ctx.stroke();
    ctx.setLineDash([]);
    if (!series.length) return;
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 2;
    ctx.beginPath();
    series.forEach((pt, idx) => {
      const x = 24 + (idx / Math.max(1, series.length - 1)) * (c.width - 40);
      const y = c.height - 20 - (pt.ttfa_ms / maxVal) * (c.height - 40);
      if (idx === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.stroke();
  };

  useEffect(() => {
    refresh();
  }, []);

  const t = summary?.metrics?.ttfa_client_monotonic_ms || {};
  const q = summary?.metrics?.quality_kpis || {};

  const saveReview = async () => {
    await apiRequest("/v1/studio/analytics/rubric", "POST", {
      session_id: sessionId,
      naturalness_1_to_5: 5,
      barge_in_quality_1_to_5: 5,
      accuracy_1_to_5: 5,
      notes,
    });
    setNotes("");
    refresh();
  };

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h2 className="text-sm font-semibold text-slate-200">Grafana-Style Telemetry &amp; Post-Call Quality</h2>
        <button className="studio-btn studio-btn-primary" onClick={refresh}>Refresh Telemetry</button>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        {[
          ["TTFA P50 / P95", `${t.p50 ?? 0} / ${t.p95 ?? 0} ms`],
          ["Entity Error Rate", `${q.eer_pct ?? 0}%`],
          ["False / Missed Int.", `${q.fir_pct ?? 0}% / ${q.mir_pct ?? 0}%`],
          ["Dead-Air Ratio", `${q.dead_air_ratio_pct ?? 0}%`],
          ["Silence Halluc.", `${q.hallucination_on_silence_pct ?? 0}%`],
          ["WS RTT P50", `${q.ws_rtt_p50_ms ?? 0} ms`],
        ].map(([label, val]) => (
          <div key={label} className="studio-card p-3.5">
            <div className="text-[10px] uppercase tracking-wider text-slate-400">{label}</div>
            <div className="text-lg font-bold text-sky-400 mt-1 font-mono">{val}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="studio-card p-5 space-y-2">
          <h3 className="text-sm font-semibold text-slate-100">Client Monotonic TTFA Series (500ms SLA)</h3>
          <canvas ref={ttfaCanvasRef} width={600} height={190} className="w-full h-[190px] rounded-xl border border-slate-800 bg-slate-950" />
        </div>
        <div className="studio-card p-5 space-y-3">
          <h3 className="text-sm font-semibold text-slate-100">Blinded Human Listening Rubric (P95 QA)</h3>
          <div className="flex gap-2">
            <input className="studio-input flex-1" value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Listening QA notes..." />
            <button className="studio-btn studio-btn-primary" onClick={saveReview}>Save</button>
          </div>
          <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-[11px] font-mono text-slate-300 max-h-36 overflow-y-auto">
            {JSON.stringify(reviews, null, 2)}
          </pre>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="studio-card p-5 space-y-2">
          <h3 className="text-sm font-semibold text-slate-100">Post-Call Data Collection Funnel &amp; Sentiment Stats</h3>
          <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-[11px] font-mono text-slate-300 max-h-56 overflow-y-auto">
            {JSON.stringify(postCall || {}, null, 2)}
          </pre>
        </div>
        <div className="studio-card p-5 space-y-2">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-100">Runtime Working Memory &amp; Persisted Transcripts</h3>
            <button className="studio-btn text-xs" onClick={async () => { await apiRequest(`/v1/studio/qa/promote/${encodeURIComponent(sessionId)}`, "POST", {}); }}>
              Promote Session to QA Regression
            </button>
          </div>
          <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-[11px] font-mono text-slate-300 max-h-56 overflow-y-auto">
            {JSON.stringify(memSnap || {}, null, 2)}
          </pre>
        </div>
      </div>

      <div className="studio-card p-5">
        <h3 className="text-sm font-semibold text-slate-100 mb-2">Prometheus Exposition (/metrics)</h3>
        <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-[11px] font-mono text-slate-300 max-h-52 overflow-y-auto">{promText}</pre>
      </div>
    </div>
  );
}
