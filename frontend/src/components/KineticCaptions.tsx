import React from "react";
import { motion, AnimatePresence } from "framer-motion";

interface KineticCaptionsProps {
  speaker: "user" | "agent" | "system";
  text: string;
  speakingRate?: number;
}

/**
 * Remocn-inspired kinetic live caption strip with staggered word reveal
 * and WCAG aria-live="polite" accessibility.
 */
export function KineticCaptions({ speaker, text, speakingRate = 1.0 }: KineticCaptionsProps) {
  if (!text) return null;
  const words = text.split(/\s+/);

  return (
    <div
      aria-live="polite"
      className="rounded-xl px-4 py-3 bg-slate-950/90 border border-slate-800/90 flex flex-wrap items-center gap-x-1.5 gap-y-1 min-h-[52px]"
    >
      <span
        className={`text-[10px] font-mono uppercase tracking-wider px-2 py-0.5 rounded mr-1 ${
          speaker === "agent"
            ? "bg-emerald-500/15 text-emerald-300"
            : speaker === "system"
            ? "bg-rose-500/15 text-rose-300"
            : "bg-sky-500/15 text-sky-300"
        }`}
      >
        {speaker}
        {speaker === "agent" && speakingRate < 0.9 ? ` · ${speakingRate}x` : ""}
      </span>
      <AnimatePresence mode="popLayout">
        {words.map((w, idx) => (
          <motion.span
            key={`${idx}-${w}`}
            initial={{ opacity: 0, y: 4 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.16, delay: Math.min(idx * 0.025, 0.35), ease: [0.22, 1, 0.36, 1] }}
            className="text-sm font-medium text-slate-100"
          >
            {w}
          </motion.span>
        ))}
      </AnimatePresence>
    </div>
  );
}
