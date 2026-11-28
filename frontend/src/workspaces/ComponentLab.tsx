import React, { useState } from "react";
import { apiRequest } from "../api";

export function ComponentLab() {
  const [nluText, setNluText] = useState("My phone is 9876543210, there is a pot whole and a street lite broken in word 12 Market Square");
  const [normText, setNormText] = useState("**Confirmed!** Your OTP for Ward 12 is 9876543210.");
  const [wavHint, setWavHint] = useState("pipe leak in Ward 12");
  const [dspOut, setDspOut] = useState("");
  const [nluOut, setNluOut] = useState("");
  const [normOut, setNormOut] = useState("");

  const uploadWav = (file?: File) => {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = async () => {
      const b64 = String(reader.result || "").split(",")[1] || "";
      const r = await apiRequest("/v1/studio/lab/wav-replay", "POST", { filename: file.name, wav_b64: b64, hint_text: wavHint });
      setDspOut(JSON.stringify(r.data, null, 2));
    };
    reader.readAsDataURL(file);
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
      <div className="studio-card p-5 space-y-3">
        <h3 className="text-sm font-semibold text-slate-100">WAV Replay, DSP &amp; Eval Gate</h3>
        <label className="block border-2 border-dashed border-slate-700 hover:border-sky-400 rounded-xl p-4 text-center text-xs text-slate-400 cursor-pointer">
          Drop or click to upload 8 kHz / 16 kHz .wav
          <input type="file" accept=".wav,audio/wav" className="hidden" onChange={(e) => uploadWav(e.target.files?.[0])} />
        </label>
        <input className="studio-input" value={wavHint} onChange={(e) => setWavHint(e.target.value)} placeholder="Optional replay hint" />
        <div className="flex flex-wrap gap-2">
          <button className="studio-btn studio-btn-primary" onClick={async () => setDspOut(JSON.stringify((await apiRequest("/v1/studio/lab/dsp", "POST", { sample_rate_hz: 8000, duration_ms: 200 })).data, null, 2))}>
            Test 8 kHz Narrowband
          </button>
          <button className="studio-btn" onClick={async () => setDspOut(JSON.stringify((await apiRequest("/v1/studio/lab/eval-gate", "POST", {})).data, null, 2))}>
            Run Full Eval Gate
          </button>
          <button className="studio-btn studio-btn-primary" onClick={async () => setDspOut(JSON.stringify((await apiRequest("/v1/studio/qa/run", "POST", {})).data, null, 2))}>
            Run 3-Layer Voice QA Personas
          </button>
        </div>
        <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-[11px] font-mono text-slate-300 max-h-64 overflow-y-auto">{dspOut || "Run a DSP or WAV test..."}</pre>
      </div>

      <div className="studio-card p-5 space-y-3">
        <h3 className="text-sm font-semibold text-slate-100">Privacy Firewall + NLU + Multi-Intent</h3>
        <textarea className="studio-input min-h-[84px]" value={nluText} onChange={(e) => setNluText(e.target.value)} />
        <button className="studio-btn studio-btn-primary w-full" onClick={async () => setNluOut(JSON.stringify((await apiRequest("/v1/studio/lab/nlu", "POST", { text: nluText })).data, null, 2))}>
          Run Scrub + Repair + Entity Graph
        </button>
        <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-[11px] font-mono text-slate-300 max-h-64 overflow-y-auto">{nluOut || "Output appears here..."}</pre>
      </div>

      <div className="studio-card p-5 space-y-3">
        <h3 className="text-sm font-semibold text-slate-100">Normalizer (0.75x), Safety &amp; Outbox</h3>
        <textarea className="studio-input min-h-[84px]" value={normText} onChange={(e) => setNormText(e.target.value)} />
        <div className="flex flex-wrap gap-2">
          <button className="studio-btn studio-btn-primary" onClick={async () => setNormOut(JSON.stringify((await apiRequest("/v1/studio/lab/normalizer", "POST", { display_text: normText, is_critical_readback: true })).data, null, 2))}>
            Normalize 0.75x
          </button>
          <button className="studio-btn studio-btn-danger" onClick={async () => setNormOut(JSON.stringify((await apiRequest("/v1/studio/lab/safety", "POST", { text: normText })).data, null, 2))}>
            Safety Check
          </button>
          <button className="studio-btn" onClick={async () => setNormOut(JSON.stringify((await apiRequest("/v1/studio/lab/post-call/process", "POST", {})).data, null, 2))}>
            Flush Outbox
          </button>
        </div>
        <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-[11px] font-mono text-slate-300 max-h-64 overflow-y-auto">{normOut || "Output appears here..."}</pre>
      </div>
    </div>
  );
}
