import React, { useState } from "react";

interface WorkflowGraphEditorProps {
  workflowConfig: any;
  onSaveWorkflow: (updated: any, reason: string) => Promise<void>;
}

/**
 * Visual Interactive Workflow & Dependency-Invalidation DAG Editor:
 * Lets you inspect slot nodes, toggle required/PII flags, add new slots,
 * and click to add/remove dependency rollback edges—all persisted via VersionedConfigStore.
 */
export function WorkflowGraphEditor({ workflowConfig, onSaveWorkflow }: WorkflowGraphEditorProps) {
  const slots: Record<string, any> = workflowConfig?.slots || {};
  const depGraph: Record<string, string[]> = workflowConfig?.dependency_graph || {};
  const slotNames = Object.keys(slots);

  const [selectedSlot, setSelectedSlot] = useState<string>(slotNames[0] || "location_address");
  const [newSlotName, setNewSlotName] = useState("");
  const [newSlotPrompt, setNewSlotPrompt] = useState("");
  const [newDepTarget, setNewDepTarget] = useState("draft_revision");

  const activeSlot = slots[selectedSlot] || {};
  const activeDeps = depGraph[selectedSlot] || [];

  const toggleRequired = async () => {
    const updated = structuredClone(workflowConfig);
    updated.slots[selectedSlot].required = !updated.slots[selectedSlot].required;
    await onSaveWorkflow(updated, `toggle_required:${selectedSlot}`);
  };

  const addEdge = async () => {
    if (!newDepTarget || activeDeps.includes(newDepTarget)) return;
    const updated = structuredClone(workflowConfig);
    updated.dependency_graph[selectedSlot] = [...(updated.dependency_graph[selectedSlot] || []), newDepTarget];
    await onSaveWorkflow(updated, `add_dag_edge:${selectedSlot}->${newDepTarget}`);
  };

  const removeEdge = async (target: string) => {
    const updated = structuredClone(workflowConfig);
    updated.dependency_graph[selectedSlot] = (updated.dependency_graph[selectedSlot] || []).filter((x: string) => x !== target);
    await onSaveWorkflow(updated, `remove_dag_edge:${selectedSlot}->${target}`);
  };

  const addSlotNode = async () => {
    const clean = newSlotName.trim().toLowerCase().replace(/\s+/g, "_");
    if (!clean || slots[clean]) return;
    const updated = structuredClone(workflowConfig);
    updated.slots[clean] = {
      kind: "FREE_TEXT",
      required: false,
      prompt: newSlotPrompt.trim() || `Please share ${clean.replace(/_/g, " ")}.`,
      min_confidence: 0.65,
      depends_on: [],
      pii: false,
    };
    updated.dependency_graph[clean] = ["draft_revision", "confirmation_count"];
    setNewSlotName("");
    setNewSlotPrompt("");
    await onSaveWorkflow(updated, `add_slot_node:${clean}`);
    setSelectedSlot(clean);
  };

  return (
    <div className="studio-card p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="text-sm font-semibold text-slate-100">Visual Workflow &amp; Dependency-Invalidation DAG</h3>
          <p className="text-xs text-slate-400">Click any slot node to inspect or rewire rollback edges live—changes hot-reload into DeclarativeFlowEngine.</p>
        </div>
        <span className="text-[11px] font-mono px-2.5 py-1 rounded-full bg-violet-500/15 text-violet-300 border border-violet-500/35">
          {slotNames.length} Nodes · Live DAG
        </span>
      </div>

      {/* Interactive Node Canvas */}
      <div className="flex flex-wrap gap-2.5 p-4 rounded-xl bg-slate-950 border border-slate-800">
        {slotNames.map((name) => {
          const s = slots[name];
          const isSelected = name === selectedSlot;
          const edges = depGraph[name] || [];
          return (
            <button
              key={name}
              onClick={() => setSelectedSlot(name)}
              className={`text-left px-3.5 py-2.5 rounded-xl border transition-all ${
                isSelected
                  ? "bg-sky-500/15 border-sky-400 shadow-[0_0_16px_rgba(56,189,248,0.22)]"
                  : "bg-slate-900 border-slate-800 hover:border-slate-600"
              }`}
            >
              <div className="flex items-center gap-2">
                <span className="text-xs font-mono font-semibold text-slate-100">{name}</span>
                {s.required && <span className="text-[9px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300">REQ</span>}
                {s.pii && <span className="text-[9px] px-1.5 py-0.5 rounded bg-rose-500/20 text-rose-300">PII</span>}
              </div>
              <div className="text-[10px] font-mono text-slate-400 mt-1">
                {s.kind} · invalidates {edges.length}
              </div>
            </button>
          );
        })}
      </div>

      {/* Selected Node Inspector & Edge Rewiring */}
      {selectedSlot && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 p-4 rounded-xl bg-slate-900/60 border border-slate-800">
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-semibold text-sky-300">Node: {selectedSlot}</span>
              <button className="studio-btn text-xs" onClick={toggleRequired}>
                Required: {activeSlot.required ? "YES" : "NO"}
              </button>
            </div>
            <p className="text-xs text-slate-300">{activeSlot.prompt || "(derived slot)"}</p>
            <div className="text-[11px] font-mono text-slate-400">
              Invalidates on edit:
              <div className="flex flex-wrap gap-1.5 mt-1.5">
                {activeDeps.map((dep) => (
                  <span key={dep} className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-slate-800 text-amber-300">
                    &rarr; {dep}
                    <button className="text-rose-400 hover:text-rose-300 ml-1" onClick={() => removeEdge(dep)} aria-label={`Remove edge ${dep}`}>&times;</button>
                  </span>
                ))}
              </div>
            </div>
            <div className="flex gap-2 pt-1">
              <select className="studio-input flex-1" value={newDepTarget} onChange={(e) => setNewDepTarget(e.target.value)}>
                {[...slotNames, "draft_revision", "confirmation_count"].map((t) => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
              <button className="studio-btn studio-btn-primary" onClick={addEdge}>Add Edge</button>
            </div>
          </div>

          <div className="space-y-2 border-t md:border-t-0 md:border-l border-slate-800 pt-3 md:pt-0 md:pl-4">
            <span className="text-xs font-semibold text-slate-300 block">Add New Slot Node to Graph</span>
            <input className="studio-input" value={newSlotName} onChange={(e) => setNewSlotName(e.target.value)} placeholder="slot_name (e.g. landmark_pincode)" />
            <input className="studio-input" value={newSlotPrompt} onChange={(e) => setNewSlotPrompt(e.target.value)} placeholder="Spoken question prompt..." />
            <button className="studio-btn w-full" onClick={addSlotNode}>+ Add Slot Node Live</button>
          </div>
        </div>
      )}
    </div>
  );
}
