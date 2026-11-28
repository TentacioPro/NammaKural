import React from "react";
import { motion } from "framer-motion";

export type VoiceVisualState = "LISTENING" | "THINKING" | "SPEAKING" | "HUMAN_HANDOFF" | "BARGE_IN";

interface VoiceOrbProps {
  state: VoiceVisualState;
  vadScore: number;
  epoch: number;
}

const STATE_META: Record<VoiceVisualState, { label: string; gradient: string; glow: string }> = {
  LISTENING: {
    label: "Listening",
    gradient: "radial-gradient(circle at 32% 30%, #7dd3fc, #0284c7 55%, #172554)",
    glow: "0 0 32px rgba(56, 189, 248, 0.42)",
  },
  THINKING: {
    label: "Thinking",
    gradient: "radial-gradient(circle at 32% 30%, #c4b5fd, #6366f1 55%, #1e1b4b)",
    glow: "0 0 32px rgba(129, 140, 248, 0.48)",
  },
  SPEAKING: {
    label: "Speaking",
    gradient: "radial-gradient(circle at 32% 30%, #6ee7b7, #059669 55%, #064e3b)",
    glow: "0 0 36px rgba(52, 211, 153, 0.55)",
  },
  HUMAN_HANDOFF: {
    label: "Human Operator Active",
    gradient: "radial-gradient(circle at 32% 30%, #fde68a, #d97706 55%, #451a03)",
    glow: "0 0 28px rgba(251, 191, 36, 0.45)",
  },
  BARGE_IN: {
    label: "Interrupted · Flushed",
    gradient: "radial-gradient(circle at 32% 30%, #fda4af, #e11d48 55%, #4c0519)",
    glow: "0 0 38px rgba(251, 113, 133, 0.65)",
  },
};

export function VoiceOrb({ state, vadScore, epoch }: VoiceOrbProps) {
  const meta = STATE_META[state] || STATE_META.LISTENING;
  const scale = state === "BARGE_IN" ? 1.14 : 1 + Math.min(vadScore, 1) * 0.14;

  return (
    <div className="flex items-center gap-4">
      <motion.div
        animate={{ scale }}
        transition={{ type: "spring", stiffness: 360, damping: 24 }}
        className="w-16 h-16 rounded-full shrink-0 orb-animate"
        style={{ background: meta.gradient, boxShadow: meta.glow }}
        role="img"
        aria-label={`Voice state: ${meta.label}`}
      />
      <div>
        <div className="flex items-center gap-2">
          <span className="text-sm font-semibold text-slate-100">{meta.label}</span>
          <span className="text-[11px] font-mono px-2 py-0.5 rounded-full bg-slate-800/90 text-sky-300 border border-slate-700">
            Epoch {epoch}
          </span>
        </div>
        <div className="mt-1.5 flex items-center gap-2">
          <div className="w-28 h-1.5 rounded-full bg-slate-800 overflow-hidden" aria-label="Voice activity level">
            <div
              className="h-full bg-gradient-to-r from-sky-400 to-emerald-400 transition-all duration-100"
              style={{ width: `${Math.round(Math.min(1, Math.max(0, vadScore)) * 100)}%` }}
            />
          </div>
          <span className="text-[11px] font-mono text-slate-400">VAD {vadScore.toFixed(2)}</span>
        </div>
      </div>
    </div>
  );
}
