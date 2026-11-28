# PRODUCT: NammaKural (நம்ம குரல்)

## Goal
Any Tamil Nadu resident reports a civic grievance by speaking Tamil, Tanglish or English, in the browser or on a phone call. NammaKural collects it in one call, then processes and submits it after the call so nobody has to navigate government websites. It covers all 38 districts, abstaining where coverage isn't verified yet.

## The one journey
1. **Consent.** An opt-in, revocable citizen mandate to file on their behalf (C70).
2. **Describe.** The citizen states the issue and place in their own words. One utterance may answer everything.
3. **Safety.** Hazard checks run on every turn. A live wire goes to 1912, plus 108/112 if someone is injured.
4. **Clarify.** Ask one question at a time, only for missing or ambiguous facts. Abstain rather than guess a ward.
5. **Confirm.** Read back slowly; two spoken "உறுதி" confirmations bound to the current revision.
6. **After the call.** Route, deduplicate, submit through an allowed channel, ingest the receipt, track the SLA, send SMS updates.

## Non-goals
Portal logins, CAPTCHA solving, relaying citizens' OTPs (I1). Claiming "filed" before the office issues a receipt.

## Locked thresholds (the agent may not relax these)
| Metric | Threshold |
|---|---|
| P0 hazard recall | 100% on the hazard suite |
| Hazard false-positive rate | ≤ 1% |
| Confidently wrong ward | ≤ 2.0% |
| Abstention rate | ≤ 15% in covered districts |
| Silence/noise hallucination | 0% |
| Speech end to first audio, browser | median ≤ 1,200 ms, P95 ≤ 2,000 ms |
| Speech end to first audio, telephony | median ≤ 1,500 ms, P95 ≤ 2,300 ms |
| Sealed-draft rate, simulator personas | ≥ 90% |
| Golden and regression suite | 100% |

## Surfaces
- **Citizen app:** approved design in `design/nammakural-revamp.html`, screens 01–08.
- **Operator console:** a backend exists. Its UI revamp is pending owner approval; don't build new operator UI yet.
