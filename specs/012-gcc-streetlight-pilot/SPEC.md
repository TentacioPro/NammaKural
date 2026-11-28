---
id: 012
title: Citizen-led GCC Ward 103 streetlight pilot
status: active
effort: high
allowed_paths:
  - backend/
  - data/civic/
  - frontend/
  - analytics/
  - tests/
  - specs/
  - README.md
  - CONTEXT.md
  - LOG.md
  - .env.example
  - Dockerfile
  - docker-compose.yml
  - index.html
---
# 012 Citizen-led GCC Ward 103 streetlight pilot

## Goal

Turn one consented Tamil or Tanglish report about a non-working public streetlight near Tower Park Back Side into a citizen-reviewed draft for Greater Chennai Corporation. Ground the destination and field guidance in the public contract.

## Non-goals

Agency filing, automated government verification, Aadhaar checks, statewide ward inference, multi-issue drafts, LiveKit, and Voice V1 integration.

## Interfaces

- Consent is explicit per complaint session. The current React client supplies the same session to its intake and media endpoints.
- The draft includes the reviewed GCC contract, location provenance, incident text, attachment metadata and a revision. Two separate spoken turns bind approval to that revision.
- A handoff gives the citizen copyable fields and public GCC channels. An outside reference remains citizen-reported.

## Invariants touched

I1 public schemas, I2 verified phone and human approval, I3 incremental intake, I4 personal data protection, I6 browser verification.

## Tempting but wrong

Treating fixture proximity as statewide ward coverage or treating the portal's visible controls as proof of server acceptance.

## Acceptance tests

- Unseen and withdrawn sessions cannot process citizen input.
- Tower Park case, early facts, conflicting location and live electrical hazard exercise the appropriate route.
- Uploads at or above the published limit cannot join the draft.
- Two separate spoken turns approve one revision. Changing the draft invalidates approval.
