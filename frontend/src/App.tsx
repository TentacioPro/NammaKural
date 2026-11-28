import React, { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { apiRequest } from "./api";
import { BrandLogo } from "./components/BrandLogo";
import { ActivityIcon, FlaskIcon, MicIcon, ShieldIcon, SlidersIcon } from "./components/Icons";
import { AgentBuilder } from "./workspaces/AgentBuilder";
import { ComponentLab } from "./workspaces/ComponentLab";
import { LivePlayground } from "./workspaces/LivePlayground";
import { TelemetryAnalytics } from "./workspaces/TelemetryAnalytics";
import { VocabAndOps } from "./workspaces/VocabAndOps";

type TabId = "live" | "builder" | "lab" | "telemetry" | "ops";

const TABS: Array<{ id: TabId; label: string; icon: React.ReactNode }> = [
  { id: "live", label: "Live Playground & Debugger", icon: <MicIcon /> },
  { id: "builder", label: "No-Code Config & MCP", icon: <SlidersIcon /> },
  { id: "lab", label: "Component & WAV Lab", icon: <FlaskIcon /> },
  { id: "telemetry", label: "Grafana Telemetry", icon: <ActivityIcon /> },
  { id: "ops", label: "Vocab, Queue & Audit", icon: <ShieldIcon /> },
];

export function App() {
  const [tab, setTab] = useState<TabId>("live");
  const [sessionId, setSessionId] = useState("studio-live-1");
  const [tier, setTier] = useState("connecting...");
  const [consentMsg, setConsentMsg] = useState("");

  useEffect(() => {
    apiRequest("/health").then((r) => {
      if (r.ok) setTier(r.data.runtime_tier || "tier0_cpu");
    });
  }, []);

  const setConsent = async (granted: boolean) => {
    const r = await apiRequest(`/v1/sessions/${encodeURIComponent(sessionId)}/consent`, "POST", { granted });
    setConsentMsg(r.ok ? (granted ? "Consent active" : "Session wiped") : "Consent error");
  };

  return (
    <div className="min-h-screen flex flex-col">
      <header className="sticky top-0 z-30 border-b border-slate-800/80 bg-[#0b101d]/90 backdrop-blur-md">
        <div className="max-w-[1440px] mx-auto px-5 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <BrandLogo />
            <span className="text-[11px] font-mono px-2.5 py-1 rounded-full bg-sky-500/15 text-sky-300 border border-sky-500/30">
              {tier}
            </span>
            {consentMsg && (
              <span className="text-[11px] font-mono px-2.5 py-1 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
                {consentMsg}
              </span>
            )}
          </div>
          <div className="flex items-center gap-2">
            <input
              className="studio-input w-40"
              value={sessionId}
              onChange={(e) => setSessionId(e.target.value)}
              aria-label="Active session ID"
            />
            <button className="studio-btn studio-btn-primary" onClick={() => setConsent(true)}>Grant Consent</button>
            <button className="studio-btn studio-btn-danger" onClick={() => setConsent(false)}>Wipe</button>
          </div>
        </div>
        <nav className="max-w-[1440px] mx-auto px-5 pb-2 flex gap-1.5 overflow-x-auto" aria-label="Studio workspaces">
          {TABS.map((t) => {
            const active = tab === t.id;
            return (
              <button
                key={t.id}
                onClick={() => setTab(t.id)}
                className={`relative inline-flex items-center gap-2 px-3.5 py-2 rounded-lg text-xs font-semibold transition-colors whitespace-nowrap ${
                  active ? "text-sky-300" : "text-slate-400 hover:text-slate-200"
                }`}
              >
                {active && (
                  <motion.span
                    layoutId="activeTabPill"
                    transition={{ type: "spring", stiffness: 420, damping: 32 }}
                    className="absolute inset-0 rounded-lg bg-sky-500/15 border border-sky-500/35 -z-10"
                  />
                )}
                {t.icon}
                {t.label}
              </button>
            );
          })}
        </nav>
      </header>

      <main className="flex-1 max-w-[1440px] w-full mx-auto px-5 py-5">
        <AnimatePresence mode="wait">
          <motion.div
            key={tab}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -4 }}
            transition={{ duration: 0.16, ease: [0.22, 1, 0.36, 1] }}
          >
            {tab === "live" && <LivePlayground sessionId={sessionId} />}
            {tab === "builder" && <AgentBuilder sessionId={sessionId} />}
            {tab === "lab" && <ComponentLab />}
            {tab === "telemetry" && <TelemetryAnalytics sessionId={sessionId} />}
            {tab === "ops" && <VocabAndOps />}
          </motion.div>
        </AnimatePresence>
      </main>
    </div>
  );
}

export default App;
