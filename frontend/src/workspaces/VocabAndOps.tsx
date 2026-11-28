import React, { useEffect, useState } from "react";
import { apiRequest } from "../api";

export function VocabAndOps() {
  const [vocabInput, setVocabInput] = useState(
    '{"slot":"location_address","wrong":"buss stand","right":"Bus Stand"}\n{"slot":"category","wrong":"no","right":"yes"}'
  );
  const [vocabOut, setVocabOut] = useState("");
  const [opsState, setOpsState] = useState<any>({});
  const [auditOut, setAuditOut] = useState("");

  const refresh = async () => {
    const r = await apiRequest("/v1/studio/ops/state");
    if (r.ok) setOpsState(r.data);
  };

  useEffect(() => {
    refresh();
  }, []);

  const trainVocab = async () => {
    const r = await apiRequest("/v1/studio/vocab/train", "POST", {
      dataset_content: vocabInput,
      dataset_format: "jsonl",
      include_live_oov_diffs: true,
      auto_promote: true,
    });
    setVocabOut(JSON.stringify(r.data, null, 2));
  };

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="studio-card p-5 space-y-3">
          <h3 className="text-sm font-semibold text-slate-100">Local 4-Layer Vocab Trainer (Denylist Enforced)</h3>
          <textarea className="studio-input font-mono text-xs min-h-[84px]" value={vocabInput} onChange={(e) => setVocabInput(e.target.value)} />
          <div className="flex flex-wrap gap-2">
            <button className="studio-btn studio-btn-primary" onClick={trainVocab}>Compile, Gate &amp; Hot-Reload</button>
            <button className="studio-btn" onClick={async () => setVocabOut(JSON.stringify((await apiRequest("/v1/studio/improve/run", "POST", { max_iterations: 3 })).data, null, 2))}>
              Run Bounded Self-Improvement Loop
            </button>
          </div>
          <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-[11px] font-mono text-slate-300 max-h-48 overflow-y-auto">{vocabOut || "Ready to train local vocab pack..."}</pre>
        </div>

        <div className="studio-card p-5 space-y-3">
          <h3 className="text-sm font-semibold text-slate-100">Day-2 Ops, Probes &amp; 65-Concept Audit</h3>
          <div className="flex flex-wrap gap-2">
            <button className="studio-btn studio-btn-danger" onClick={async () => { await apiRequest("/v1/studio/ops/controls", "POST", { kill_switch: true }); refresh(); }}>Kill Switch ON</button>
            <button className="studio-btn" onClick={async () => { await apiRequest("/v1/studio/ops/controls", "POST", { kill_switch: false }); refresh(); }}>Clear Kill Switch</button>
            <button className="studio-btn" onClick={async () => setAuditOut(JSON.stringify((await apiRequest("/v1/studio/ops/probes")).data, null, 2))}>Synthetic Probes</button>
            <button className="studio-btn studio-btn-primary" onClick={async () => setAuditOut(JSON.stringify((await apiRequest("/v1/studio/ops/audit-65")).data, null, 2))}>Audit 65 Concepts</button>
          </div>
          <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-[11px] font-mono text-slate-300 max-h-48 overflow-y-auto">{auditOut || "Run synthetic probes or 65-concept audit..."}</pre>
        </div>
      </div>

      <div className="studio-card p-5">
        <div className="flex justify-between items-center mb-3">
          <h3 className="text-sm font-semibold text-slate-100">Government Portal Grievance Queue &amp; Honest Lifecycle Tracker</h3>
          <button className="studio-btn" onClick={refresh}>Refresh Queue</button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-xs">
            <thead className="text-slate-400 border-b border-slate-800">
              <tr><th className="p-2 text-left">Case ID</th><th className="p-2 text-left">Status</th><th className="p-2 text-left">Rev</th><th className="p-2 text-left">Agency</th><th className="p-2 text-left">Submitted?</th></tr>
            </thead>
            <tbody>
              {(opsState.cases || []).map((c: any) => (
                <tr key={c.case_id} className="border-b border-slate-800/60">
                  <td className="p-2 font-mono text-sky-300">{c.case_id}</td>
                  <td className="p-2"><span className="px-2 py-0.5 rounded-full bg-slate-800 text-amber-300 font-mono">{c.status}</span></td>
                  <td className="p-2">v{c.draft_revision} ({c.confirmation_count}/2)</td>
                  <td className="p-2">{c.slots?.target_agency || "--"}</td>
                  <td className="p-2 font-mono">{c.handoff_package ? String(c.handoff_package.submitted) : "--"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
