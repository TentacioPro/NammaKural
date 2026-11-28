# PRODUCT

Goal: any Tamil Nadu resident reports a civic grievance by speaking Tamil/Tanglish; NammaKural
collects it in one call, then processes and submits it after the call so nobody navigates
government websites. All 38 districts.

The one journey: call -> consent -> describe issue + place -> confirm twice -> post-call routing,
submission via an allowed channel, receipt, SMS updates.

Non-goals: logging into portals, solving CAPTCHAs, relaying citizen OTPs (I1).

Locked quality thresholds (the agent may not relax these):
- P0 hazard recall: 100% on the hazard suite; hazard false-positive rate <= 1%.
- Confident wrong ward: <= 2.0%; abstention rate: <= 15% (M3 suite, all districts).
- Speech-end to first audio: median <= 1200 ms, P95 <= 2000 ms (browser); +300 ms on telephony.
- Sealed-draft rate on simulator personas: >= 90%.
