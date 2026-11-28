import React from "react";

/**
 * Bespoke geometric SVG brand mark (logo-design-skill):
 * Combines a balanced acoustic wave triad inside an optical civic-node squircle
 * with clean stroke weights and crisp scaling from 24px to 64px.
 */
export function BrandLogo({ size = 34 }: { size?: number }) {
  return (
    <div className="inline-flex items-center gap-2.5 select-none">
      <svg
        width={size}
        height={size}
        viewBox="0 0 40 40"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
      >
        <defs>
          <linearGradient id="ovdGrad" x1="4" y1="4" x2="36" y2="36" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#38BDF8" />
            <stop offset="55%" stopColor="#6366F1" />
            <stop offset="100%" stopColor="#34D399" />
          </linearGradient>
        </defs>
        <rect x="2" y="2" width="36" height="36" rx="11" fill="#0B1221" stroke="url(#ovdGrad)" strokeWidth="2" />
        <path d="M12.5 16.5V23.5" stroke="#38BDF8" strokeWidth="2.6" strokeLinecap="round" />
        <path d="M20 11.5V28.5" stroke="url(#ovdGrad)" strokeWidth="2.8" strokeLinecap="round" />
        <path d="M27.5 16.5V23.5" stroke="#34D399" strokeWidth="2.6" strokeLinecap="round" />
      </svg>
      <div className="leading-tight">
        <div className="text-[15px] font-semibold tracking-[-0.02em] text-slate-50">
          OpenVoice<span className="text-sky-400">Drafter</span>
        </div>
        <div className="text-[11px] font-medium tracking-wide text-slate-400">
          Studio &middot; Diagnostics
        </div>
      </div>
    </div>
  );
}
