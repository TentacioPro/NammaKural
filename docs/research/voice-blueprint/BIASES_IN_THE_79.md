# What narrowed the old 79-concept map (29 Nov 2026)

The old map is `docs/build/CONCEPTS.json`: 79 concepts, 254 criteria. It was written for one workflow: a citizen calls, describes a civic complaint in Tamil, confirms twice, and the complaint is filed. These counts come from a regex pass over titles and summaries (`bias_check.py` in this folder).

| Bias | Count | Examples | Effect |
|---|---|---|---|
| Civic-workflow wording | 34 of 79 | C26–C31 phrase flow concepts as slots, wards and agencies; C50–C57 as consent, OTP, petitions | Generic engineering (e.g. a dialogue state machine) is hidden inside product rules, so it's judged by product tests only |
| Tamil-specific wording | 31 of 79 | C13 Tamil backchannels, C44 politeness, C46 Tamil Unicode TTS text | The language is the *test data*, not the concept; the concept (backchannel handling, register, script normalisation) applies to every language |
| A vendor in the concept itself | 11 of 79 | C1 LiveKit, C11 Silero, C18 Sarvam, C57 PostgreSQL, C64 Gemma | The concept reads as "use X", so a build can claim it by importing X, or fail it by choosing Y |
| A number in the title | 13 of 79 | C9 150–250 ms, C7 −55 dBFS, C49 0.75× | Parameters frozen as concepts; tuning becomes a spec change |
| A whole pillar for one product | 14 of 79 | C66–C79 statewide civic | Correct for the product, but it sat beside engineering concepts as equals, and inflated the count |

## What the map never had
Counting the new blueprint's generic concepts that have no old equivalent: **113 of 201**. Whole layers had no concept at all:
- **A** product and conversation design (charter, repair strategy, closing a call);
- **B** client SDK (capture thread, reconnect, device changes, protocol versioning);
- **J** knowledge and memory;
- **U** platform (CI/CD, reproducible builds, scaling, backups);
- **V** reliability (failover, runbooks, postmortems);
- **W** governance (licences, model cards, fairness).

Others were thin:
- **O** security: only consent, OTP and PII. No session auth, secrets, TLS, CORS or supply chain.
- **Q** testing: replay and simulator, but no WER, turn-taking suite, load, fault injection, coverage matrix or canary.
- **H** LLM: only the fast path and state card. No streaming, structured output, prompt versioning, grounding or retries.

## The shape of the bias
The map was written *outward from the bugs we had seen* (live trace L1–L46, reviews E1–E10). That made it sharp on turn-taking and Tamil speech, and blind to everything a production system needs that hadn't failed yet because it had never been run: auth, scaling, deploys, load, outages.

## How the new map avoids this
- **Concepts are capabilities, not vendors.** Vendors and defaults go in `references.json` (from the open-source survey), per concept.
- **Numbers live in criteria, as targets.** They can be tuned without renaming the concept.
- **Tamil and civic material is test data or layer Z.** For example, "stop words act within 300 ms" is generic; "நிறுத்து" is a test case.
- **Every layer gets a concept** even if the product doesn't need it yet; `N` (not needed yet) records that decision explicitly instead of leaving a silent hole.
