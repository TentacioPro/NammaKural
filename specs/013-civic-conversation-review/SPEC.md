---
id: 013
title: Civic conversation recovery and review
status: active
effort: high
allowed_paths:
  - backend/
  - frontend/
  - tests/
  - specs/
  - README.md
  - CONTEXT.md
  - LOG.md
---
# 013 Civic conversation recovery and review

## Goal

Keep the React voice agent in its grievance drafting role. Preserve confirmed intake facts across interruptions and let operators review call outcomes, sentiment cues, and the speech-to-playback budget.

## Non-goals

Aadhaar identity verification, agency submission, full-duplex media provider migration, speculative writes from partial audio and transcript export.

## Interfaces

- The React cases use deterministic role, issue, location, safety and readback responses. The active draft is independent of audio playback and request history requires a signed-in account.
- A playback interruption records only the turn and played milliseconds. The app removes the interrupted reply from future conversation context, keeps the grievance slots, and reopens listening.
- The operator Conversations tab uses the selected call's redacted event analysis from `/api/telemetry/runs`. Charts show actual speech-end-to-playback versus 500 ms and stage timings without stacking overlapping clocks.
- An explicit spoken end-call request is a deterministic client action. GPS and complaint routing use existing scoped workflow, consent, and citizen review.

## Invariants touched

I1 public channels, I2 explicit approval and citizen handoff, I3 ask for missing facts, I4 no personal data in operator telemetry, I6 verify the responsive UI.

## Tempting but wrong

Feeding unheard assistant content into the next response, treating sentiment cues as a diagnosis, or summing overlapping stage medians.

## Acceptance tests

- Local demo and account sessions respond with the civic role. A follow-up after interrupted clarification preserves the issue and asks for the missing incident location.
- Conversation analysis distinguishes drafts, safety exits, review and saved history. Historical data without a sentiment cue stays unscored.
- The pilot keeps the React and FastAPI HTTP transport and shows measured latency versus the target.

## Azure reference

- The private Azure Voice Live gateway cancels generation on user speech and emits tool calls and results. Its browser clears the playback queue. Its production notes identify exact played-audio accounting as future work. [Gateway](https://github.com/TentacioPro/azure-voice-live-agent/blob/main/apps/gateway/src/voice-session.ts) · [Browser hook](https://github.com/TentacioPro/azure-voice-live-agent/blob/main/apps/web/src/hooks/useVoiceAgent.ts) · [Production gaps](https://github.com/TentacioPro/azure-voice-live-agent/blob/main/docs/PRODUCTION-GAPS.md)
- For a separate realtime experiment, compare client playback acknowledgements with provider cancellation and conversation-item truncation. Let partial input prefetch verified locality candidates and schemas. Accept a final transcript before committing draft edits or confirmation. [Microsoft interruption guidance](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-voice-live-auto-truncation) · [Azure function calls](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-voice-live-function-calling)
