import React from "react";

interface IconProps {
  className?: string;
}

/** Custom crafted Spotkit-style SVG icons (1.75px optical stroke, crisp 20x20 grid). */
export const MicIcon = ({ className = "w-4 h-4" }: IconProps) => (
  <svg className={className} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <rect x="7" y="2.5" width="6" height="10" rx="3" />
    <path d="M4.5 9.5a5.5 5.5 0 0 0 11 0M10 15v3M7.5 18h5" />
  </svg>
);

export const SlidersIcon = ({ className = "w-4 h-4" }: IconProps) => (
  <svg className={className} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M3 5h14M3 10h14M3 15h14" />
    <circle cx="7" cy="5" r="2" fill="#0e131f" />
    <circle cx="13" cy="10" r="2" fill="#0e131f" />
    <circle cx="9" cy="15" r="2" fill="#0e131f" />
  </svg>
);

export const FlaskIcon = ({ className = "w-4 h-4" }: IconProps) => (
  <svg className={className} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M8 3h4M8.5 3v4.5L4.2 15a1.5 1.5 0 0 0 1.3 2.25h9A1.5 1.5 0 0 0 15.8 15l-4.3-7.5V3" />
    <path d="M6.5 12.5h7" />
  </svg>
);

export const ActivityIcon = ({ className = "w-4 h-4" }: IconProps) => (
  <svg className={className} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M2.5 10.5h3l2.2-5.5 3.6 10 2.2-4.5h4" />
  </svg>
);

export const ShieldIcon = ({ className = "w-4 h-4" }: IconProps) => (
  <svg className={className} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M10 2.5 4 5v4.5c0 4 2.6 6.8 6 8 3.4-1.2 6-4 6-8V5l-6-2.5Z" />
    <path d="m7.5 10 1.8 1.8L13 8" />
  </svg>
);

export const BoltIcon = ({ className = "w-4 h-4" }: IconProps) => (
  <svg className={className} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M11 2.5 4.5 11H10l-1 6.5 6.5-8.5H10l1-6.5Z" />
  </svg>
);

export const HistoryIcon = ({ className = "w-4 h-4" }: IconProps) => (
  <svg className={className} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M3.5 10a6.5 6.5 0 1 0 1.8-4.5L3.5 7M3.5 3.5V7H7" />
    <path d="M10 6.5V10l2.5 1.5" />
  </svg>
);
