# DESIGN: theme "Theru" (தெரு, street)

Source of truth for UI. Visual reference: `design/nammakural-revamp.html` (open it in a browser). **Citizen screens 01–08 are approved. Operator studio screens 09–24 are a proposal awaiting owner approval; do not build them until approved.**

## Direction
- **Artifact:** a mobile-first, conversational citizen app.
- **Adjectives:** trustworthy, warm, plain-spoken, quick, accountable.
- **Signature move:** the **petition slip**. The grievance fills in line by line while the citizen speaks, under a dashed tear-off top edge, with a turmeric revision stamp (`திருத்தம் N`). Editing any line bumps the stamp and voids the confirmation ticks.

## Tokens (copy from the `:root` block of the reference HTML)
- **Fonts:** display Anek Tamil (600–800, `font-stretch: 92%`); body Mukta Malar; numbers, IDs and times in IBM Plex Mono with tabular numerals. Never Inter, Roboto or system-ui as the primary face.
- **Type scale:** ratio 1.25 on a 16 px base (0.8, 0.9, 1, 1.25, 1.5625, 1.953, 2.441 rem).
- **Colour (OKLCH):**
  - **Neem accent:** action and listening state, `oklch(.45 .1 168)`.
  - **Turmeric:** stamps only.
  - **Danger:** P0 only.
  - **Amber:** "thinking" and SLA risk.
  - **Ink and neutral ground:** text and canvas.
  - **No indigo or violet.**
  - Text on a tinted surface uses a same-hue `*-soft-fg` token, never grey.
  - Dark mode is designed separately with lightness elevation, not inverted.
- **Spacing:** 4 px base (4, 8, 12, 16, 24, 32, 48, 64).
- **Radius:** 6 px for controls, 12 px for panels. **Edges, not shadows.**
- **Targets:** at least 44 px; call controls 56 px.
- **Motion:** 120, 200 and 320 ms with `cubic-bezier(.23,1,.32,1)`. Animate only transform and opacity. The level meter moves only while really listening. `prefers-reduced-motion` swaps movement for a fade.

## Citizen screens
| # | Screen | Must have |
|---|---|---|
| 01 | Welcome & consent | One decision: the consent sheet before the mic opens; "Type instead" is a full alternative |
| 02 | Live call | Voice ring with one state at a time (listening/thinking/speaking), the latest caption only, the petition slip, and a dock (pause, location, photo, End in red) |
| 03 | Clarify | One voice question plus tappable answers plus "Use my location"; never guess a ward |
| 04 | Safety interrupt | A full-red surface with dial buttons 1912 and 108; the complaint can resume later |
| 05 | Read back & confirm | Slow readback, two ticks, mandate switch, the real channel named in "Sent by" |
| 06 | After the call | A timeline where each step names its actor (you, our team, the office); the ticket number appears only after a real receipt |
| 07 | My requests | A short list with status words that match the timeline |
| 08 | Sign-in & typing | Phone-possession OTP labelled "not Aadhaar"; one free-text box that produces the same slip |

## Language
Tamil leads and English supports, both on screen; there's no language toggle wall. The agent mirrors the caller's code-mix. Every state uses an icon and a word, never colour alone.

## Quality gate
`impeccable detect --json` must return `[]` on each page. Playwright: 0 console errors, 0 horizontal overflow at 1440, 768 and 390 px. Focus is visible everywhere.
