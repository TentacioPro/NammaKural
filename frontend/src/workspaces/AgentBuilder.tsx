import React, { useEffect, useState } from "react";
import { apiRequest } from "../api";
import { HistoryIcon } from "../components/Icons";
import { WorkflowGraphEditor } from "../components/WorkflowGraphEditor";

interface AgentBuilderProps {
  sessionId: string;
}

const DOMAINS = ["providers", "workflow", "locale", "channel", "agent_and_tools", "vocab_pack"] as const;

export function AgentBuilder({ sessionId }: AgentBuilderProps) {
  const [domains, setDomains] = useState<Record<string, any>>({});
  const [selectedDomain, setSelectedDomain] = useState<string>("providers");
  const [editorText, setEditorText] = useState("{}");
  const [reason, setReason] = useState("");
  const [revisions, setRevisions] = useState<any[]>([]);
  const [toolsState, setToolsState] = useState<any>({});
  const [subagentTarget, setSubagentTarget] = useState("status_tracker");
  const [mcpId, setMcpId] = useState("civic_mcp");
  const [mcpUrl, setMcpUrl] = useState("http://localhost:9000/mcp");
  const [statusMsg, setStatusMsg] = useState("");

  const loadAll = async () => {
    const [cfg, tools] = await Promise.all([apiRequest("/v1/studio/config/domains"), apiRequest("/v1/studio/tools/state")]);
    if (cfg.ok) {
      setDomains(cfg.data.domains || {});
      setRevisions(cfg.data.recent_revisions || []);
      setEditorText(JSON.stringify((cfg.data.domains || {})[selectedDomain] || {}, null, 2));
    }
    if (tools.ok) setToolsState(tools.data);
  };

  useEffect(() => {
    loadAll();
  }, []);

  const switchDomain = (dom: string) => {
    setSelectedDomain(dom);
    setEditorText(JSON.stringify(domains[dom] || {}, null, 2));
  };

  const saveDomain = async () => {
    try {
      const parsed = JSON.parse(editorText);
      const r = await apiRequest(`/v1/studio/config/${selectedDomain}`, "PUT", {
        config: parsed,
        reason: reason.trim() || "react_studio_edit",
      });
      setStatusMsg(r.ok ? `Applied ${r.data.revision.rev_id}` : JSON.stringify(r.data));
      setReason("");
      loadAll();
    } catch (e: any) {
      setStatusMsg(`Invalid JSON: ${e.message}`);
    }
  };

  const restoreRev = async (revId: string) => {
    const r = await apiRequest(`/v1/studio/config/restore/${revId}`, "POST", {});
    setStatusMsg(r.ok ? `Restored from ${revId}` : JSON.stringify(r.data));
    loadAll();
  };

  const applyPreset = async (preset: string) => {
    const r = await apiRequest("/v1/studio/ops/providers", "POST", { layer: "preset", provider: preset });
    setStatusMsg(r.ok ? `Preset active: ${preset}` : JSON.stringify(r.data));
    loadAll();
  };

  const registerMcp = async () => {
    const r = await apiRequest("/v1/studio/tools/mcp", "POST", {
      server_id: mcpId,
      name: mcpId,
      url: mcpUrl,
      approval_policy: "require_approval",
    });
    setStatusMsg(r.ok ? `Registered MCP server: ${mcpId}` : JSON.stringify(r.data));
    loadAll();
  };

  const transferSubagent = async () => {
    const r = await apiRequest(`/v1/studio/sessions/${encodeURIComponent(sessionId)}/transfer-agent`, "POST", {
      target_agent_id: subagentTarget,
      reason: "studio_routing",
    });
    setStatusMsg(r.ok ? `Transferred session to ${subagentTarget}` : JSON.stringify(r.data));
    loadAll();
  };

  const transferHuman = async () => {
    const r = await apiRequest(`/v1/studio/sessions/${encodeURIComponent(sessionId)}/transfer-human`, "POST", {
      target_queue: "civic_supervisor_desk",
      whisper_summary: "Warm handoff triggered from Agent Builder",
    });
    setStatusMsg(r.ok ? "Warm human transfer executed (HUMAN_HANDOFF active)" : JSON.stringify(r.data));
    loadAll();
  };

  return (
    <div className="space-y-4">
      {statusMsg && (
        <div className="px-4 py-2.5 rounded-xl bg-sky-500/15 border border-sky-500/35 text-xs font-mono text-sky-200">
          {statusMsg}
        </div>
      )}

      {domains.workflow && (
        <WorkflowGraphEditor
          workflowConfig={domains.workflow}
          onSaveWorkflow={async (updated, why) => {
            const r = await apiRequest("/v1/studio/config/workflow", "PUT", { config: updated, reason: why });
            setStatusMsg(r.ok ? `DAG updated (${r.data.revision.rev_id})` : JSON.stringify(r.data));
            await loadAll();
          }}
        />
      )}

      {/* 1-Click Stack Presets */}
      <div className="studio-card p-5">
        <h3 className="text-sm font-semibold text-slate-100 mb-3">1-Click Runtime &amp; Model Stack Presets</h3>
        <div className="flex flex-wrap gap-2">
          <button className="studio-btn studio-btn-primary" onClick={() => applyPreset("tier0_cpu")}>Tier 0 · Zero-Key CPU</button>
          <button className="studio-btn" onClick={() => applyPreset("gemma4_e2b")}>Gemma 4 E2B Q4_K_M (Local)</button>
          <button className="studio-btn" onClick={() => applyPreset("sarvam_e2e")}>Sarvam AI End-to-End</button>
          <button className="studio-btn" onClick={() => applyPreset("deepgram_gemma4")}>Deepgram Nova-3 + Gemma 4 + Aura</button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* No-Code Pipeline Config Editor + Time-Travel Restore */}
        <div className="lg:col-span-7 studio-card p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-100">No-Code Pipeline Config (All 6 Domains)</h3>
            <span className="text-[11px] font-mono text-emerald-300">Live Hot-Reload + SQLite Audit</span>
          </div>
          <div className="flex flex-wrap gap-2">
            <select className="studio-input flex-1" value={selectedDomain} onChange={(e) => switchDomain(e.target.value)}>
              {DOMAINS.map((d) => <option key={d} value={d}>{d}</option>)}
            </select>
            <input className="studio-input flex-1" value={reason} onChange={(e) => setReason(e.target.value)} placeholder="Audit reason (e.g. tune endpointing)" />
            <button className="studio-btn studio-btn-primary" onClick={saveDomain}>Apply Live</button>
          </div>
          <textarea className="studio-input font-mono text-xs min-h-[240px]" value={editorText} onChange={(e) => setEditorText(e.target.value)} />

          <div className="pt-2">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
              <HistoryIcon /> Traceable Revision History (1-Click Restore)
            </div>
            <div className="max-h-44 overflow-y-auto border border-slate-800 rounded-lg">
              <table className="w-full text-xs">
                <thead className="bg-slate-900/90 text-slate-400">
                  <tr><th className="p-2 text-left">Rev</th><th className="p-2 text-left">Domain</th><th className="p-2 text-left">Changed</th><th className="p-2 text-right">Action</th></tr>
                </thead>
                <tbody>
                  {revisions.map((rv) => (
                    <tr key={rv.rev_id} className="border-t border-slate-800/70">
                      <td className="p-2 font-mono text-sky-300">{rv.rev_id}</td>
                      <td className="p-2">{rv.domain}</td>
                      <td className="p-2 text-slate-400 truncate max-w-[180px]">{(rv.changed_keys || []).join(", ")}</td>
                      <td className="p-2 text-right">
                        <button className="text-xs px-2.5 py-1 rounded bg-slate-800 hover:text-sky-300" onClick={() => restoreRev(rv.rev_id)}>Restore</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        {/* MCP, Webhook Tools & Subagent/Human Transfer */}
        <div className="lg:col-span-5 studio-card p-5 space-y-4">
          <h3 className="text-sm font-semibold text-slate-100">Tools, MCP Servers &amp; Transfers</h3>
          <div className="space-y-2">
            <label className="text-[11px] uppercase tracking-wider text-slate-400 font-semibold block">Subagent / Human Transfer</label>
            <div className="flex gap-2">
              <select className="studio-input flex-1" value={subagentTarget} onChange={(e) => setSubagentTarget(e.target.value)}>
                <option value="intake_primary">intake_primary</option>
                <option value="emergency_triage">emergency_triage</option>
                <option value="status_tracker">status_tracker</option>
              </select>
              <button className="studio-btn studio-btn-primary" onClick={transferSubagent}>Transfer</button>
            </div>
            <button className="studio-btn studio-btn-danger w-full" onClick={transferHuman}>Warm Human Transfer (HITL)</button>
          </div>

          <div className="space-y-2 pt-2 border-t border-slate-800">
            <label className="text-[11px] uppercase tracking-wider text-slate-400 font-semibold block">Register MCP Server (JSON-RPC 2.0)</label>
            <input className="studio-input" value={mcpId} onChange={(e) => setMcpId(e.target.value)} placeholder="server_id" />
            <input className="studio-input" value={mcpUrl} onChange={(e) => setMcpUrl(e.target.value)} placeholder="http://localhost:9000/mcp" />
            <button className="studio-btn w-full" onClick={registerMcp}>Add MCP Server (Require Approval)</button>
          </div>

          <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-[11px] font-mono text-slate-300 max-h-56 overflow-y-auto">
            {JSON.stringify(toolsState, null, 2)}
          </pre>
        </div>
      </div>
    </div>
  );
}
