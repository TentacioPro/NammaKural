# From prototype to product: where NammaKural stands (29 Nov 2026)

This note answers what it takes to turn NammaKural into a real product and not a prototype. It also covers the limits and the openings, what can be reused elsewhere, what is still pending, and what another state would need.

It rests on:
- build 5 as run on 29 Nov (51 tests, golden 35/35, live golden 20/20, the concept audit);
- the build 4 live calls (L1–L46);
- the three research notes in `docs/research/2026-11-29-tn-*.md`;
- the console benchmark and the studio mockup.

## 1. Where it stands

| Area | State in build 5 | Evidence |
|---|---|---|
| Voice loop (speech-to-text → dialogue → speech) | Works end to end with Sarvam. Its own gates pass. **Not yet re-tested on live calls** (build 4 scored 0 of 10 fully correct) | `eval/live_golden.py` 20/20; live trace L1–L46 |
| Turn-taking | Two heuristics: an energy-based speech detector, and a rule-based end-of-turn guess from the transcript. Wait times per answer type and backchannel words are set in YAML. Barge-in cancels by turn epoch. **No model-based turn detection; not tunable live in the UI** | `backend/adapters/vad.py`, `backend/core/turn_coordinator.py`, `config/locales/tamil_tanglish.yaml` |
| What the agent asks | A fixed slot list (issue, place, since, name, phone, confirm). It is **not** driven by what the chosen channel requires | `config/workflows/grievance_v1.yaml`; compare with `docs/research/2026-11-29-tn-intent-to-fields.md` |
| Routing | Chennai uses a few verified landmarks. Everywhere else, the call resolves to **the district plus one assumed local body**, and every complaint goes to the CM Cell email. Kumbakonam isn't found | resolver probe on build 5 |
| Location from voice | Plain text matching against about 20 aliases. No ward polygons, no LGD codes, no sound-alike Tamil matching, no per-call key terms | `data/geo/*.json`; location research |
| Post-call | Sealed cases reach the outbox, which validates, groups duplicates, writes the petition and attaches the mandate. But: **delivery uses one global channel**; sandbox modes **invent receipts and mark them VERIFIED**; **nothing is really sent**; no reading of replies, status loop or citizen updates; the outbox runs inside the call | `backend/post_call/outbox_worker.py`, `backend/api/app.py` |
| Concepts | 79 concepts and 254 criteria; **74 criteria tested, 0 concepts fully verified**, 71 partial, 8 need live keys | `eval/audit_65_concepts.py` on build 5 |
| Analytics | First-audio latency, entity error rate, false and missed interruptions, dead air and silence hallucination counters. **No WER or CER, no provider usage or cost ingestion**, no per-turn waterfall | `backend/telemetry/metrics.py` |
| UI | Citizen screens 01–08 are built. The studio is the old Tailwind one: post-call appears as a JSON dump and a "Flush Outbox" button. The Theru studio (26 screens) exists **only as a mockup** | `frontend/src/workspaces/*`; `frontend/mockups/nammakural-revamp.html` |
| API | Session, turn, voice WebSocket, and about 45 studio routes. **No `/cases` API, no citizen status API, no versioning** | `routes_studio.py`, `app.py` |
| Deployment | Dockerfile. The production compose starts Postgres and PostGIS, **but the app still writes to SQLite**. Studio auth applies only if `OVD_OPS_API_KEY` is set. No HTTPS or ingress, backups, or secrets handling | `docker-compose.prod.yml` |
| Testing | 9 test files and 51 unit-level tests; 4 simulated callers; golden text cases. **No load test, no real-audio replay without a key, no browser end-to-end, no channel-contract tests against live pages** | `tests/`, `eval/` |
| Data | 38 Collectorate emails, 25 corporations, 133 municipal emails and 16 departments are **researched but not loaded**. Field contracts are full for 4 channels and partial for the rest | `docs/research/*.json` |

**In one line:** the conversation shell is close to demo quality. Underneath it, the three things that give it value are not built: the right questions per complaint, the right office anywhere in TN, and a complaint that actually arrives and is followed up.

## 2. What makes it a product, not a prototype
A product here means three things. A citizen anywhere in TN can call and be understood. The complaint reaches the office that can act, in a form that office accepts. And the citizen hears back what happened. All of it must be honest about every step, measured, and safe with personal data.

Nine workstreams, in dependency order. Each ends with "done when", a test you can see.

### W1. Civic data packs (the foundation; most of the rest depends on it)
- Turn the research JSONs into **versioned, reviewed data packs**, each row with its source URL and check date. They cover the channel registry, the intent-to-route table, the channel field contracts, and the gazetteer.
- Build the gazetteer:
  - districts, local bodies and wards from LGD (downloaded by hand, since it sits behind a CAPTCHA);
  - ward polygons where they exist (Chennai, Coimbatore, Tiruchirappalli in OSM, OpenCity KMLs);
  - landmarks with Tamil, Tanglish and English aliases;
  - sound-alike keys for ழ/ள/ல, ண/ன/ந and ற/ர.
- Refresh it on a schedule, with a contract check that alarms when a portal's form changes.
- *Done when:* every one of the 25 corporations and 38 Collectorates resolves to a stored channel. No address is ever built from a pattern. A changed portal form fails a nightly check.

### W2. Intake driven by the channel contract (the right data points by voice)
- After the issue is classified and the route chosen, the agent asks for **exactly the fields that route needs**, and no more (I3). Examples:
  - the electricity service number for a billing complaint;
  - the ration card for PDS;
  - a nearby landmark when the ward isn't certain;
  - a photo for TNPCB, if the citizen wants to add one.
- **Hybrid capture** where speech is weak: typing for numbers, a GPS or WhatsApp location pin, a photo upload, a phone number confirmed by OTP (I2). The agent switches to typing after two failed tries.
- *Done when:* each of the 17 intents is replayed with real audio, and the case holds every required field of its channel's contract, with nothing extra.

### W3. Location resolution
Build the pipeline from the location research:
1. key terms for Saaras on each turn (at most 50);
2. the caller's place words kept verbatim;
3. relative phrases parsed ("back side", "kitta", "opposite");
4. transliteration plus sound keys;
5. narrowing to the district first;
6. ward from polygons, or village → panchayat → block from LGD;
7. commit only above a threshold, otherwise ask for one landmark;
8. after two failures, file at town or block level with the ward marked unknown.

*Done when:* on a recorded set across all 38 districts, the local body is right ≥ 95% of the time, the ward is right ≥ 85% where polygons exist, and invented streets are 0.

### W4. Post-call engine (where the value is)
- A durable queue (Postgres) with a **separate worker process** and retries with backoff.
- **Delivery through the case's own channel.**
- Honest states: DRAFT → SEALED → SENT → ACKNOWLEDGED (receipt or ticket) → IN_PROGRESS → RESOLVED / REJECTED / ESCALATED. Also HANDED_OFF, where the citizen files with a pre-filled form.
- **Never "VERIFIED" without the office's own reference.**
- Supporting pieces:
  - a real email sender (sender domain with SPF and DKIM);
  - a mailbox reader that extracts ticket numbers from replies;
  - SLA timers and escalation (office → Collectorate → CM Helpline 1100);
  - grouping of duplicate complaints;
  - a dead-letter queue with resend;
  - Tamil status messages to the citizen by SMS or WhatsApp.
- *Done when:* a sealed case moves through every state on a test mail server. Retries survive a worker restart. No case shows a receipt that the office didn't send.

### W5. Delivery partnerships (not code; needs the owner)
- **Email to official addresses with the citizen's recorded mandate** is the widest channel the research found: 221 of 358 routes. It still needs a sending identity and a decision to send real complaints.
- **WhatsApp Business:** Meta approval and message templates.
- **APIs:** none of the channels the research found publishes a public filing API. A pilot with one corporation (an API or a shared inbox) would turn "sent" into "received".
- *Done when:* one corporation accepts our cases and replies in a way we can read.

### W6. Platform
- Postgres for real; a worker separate from the API; auth for operators (roles: viewer, operator, admin) and for citizens (mobile number and OTP).
- An HTTPS ingress, secrets in a vault, backups, and rate limits.
- OpenTelemetry traces with no personal data, and dashboards and alerts that feed the Overview screen.
- A versioned public API: `/v1/cases`, `/v1/cases/{id}/status`, plus webhooks for partners.
- *Done when:* a fresh deploy from one command passes smoke tests; a pod kill loses no case; the API is documented with OpenAPI.

### W7. Quality measurement
- **Speech-to-text WER and CER** on a labelled Tamil, Tanglish and English test set, split by region, gender, age and channel (phone at 8 kHz, browser).
- Entity accuracy for place, issue and numbers; routing accuracy (office right); end-to-end "fully correct" rate.
- Latency per stage, and cost per sealed complaint.
- **Provider usage ingestion:** STT seconds and TTS characters from Sarvam, reconciled against our own counts.
- *Done when:* every release shows these numbers against the previous one, and the gates block a regression.

### W8. Product UI
- Port the Theru studio into the app with real data only: Overview, Calls, Case queue, Case detail, Call review, Quality and cost, and Ops (the API map is in `docs/build/studio_screen_api_map.md`).
- Add a **citizen status page and messages**: "your complaint is with GCC Zone 8, ticket …, due …".
- *Done when:* `impeccable` returns `[]`, Playwright passes at 3 widths, and an operator can take a case from sealed to resolved without leaving the studio.

### W9. Trust and compliance
- DPDP Act readiness: a consent record, purpose limitation, separate retention for audio and transcripts, deletion on request, and a breach process.
- Mandate wording reviewed by a lawyer.
- Anti-abuse: the 24-hour cooldown, rate limits per number, and spam detection.
- An accessibility audit.
- A public, plain-Tamil statement of what the service can and cannot do.
- *Done when:* a privacy review signs off, and a citizen can hear, in Tamil, what is stored and how to delete it.

**Rough sizing** (agent iterations as used so far):
- W1–W4 and W6–W7 to a **supervised pilot in one city**: about 4–6 iterations, with the owner doing the live tests and the data review.
- A public launch in that city: about 4–6 more, plus W5 and W9, which depend on people, not code.
- Statewide: W1 data for every local body. That's data work and partnerships more than iterations.

## 3. Limitations to state plainly
- **We don't control resolution.** At best we deliver well-formed, well-routed complaints and chase them; the office decides. "Resolved" is the office's word, not ours.
- **Most channels have no API.** Email and handoff are the realistic paths; portals behind OTP or CAPTCHA stay the citizen's to submit (I1).
- **Data decays.** Commissioner emails (the municipal list dates from April 2023), WhatsApp numbers and portal forms change without notice. This needs a paid-for refresh loop.
- **Village coverage is thin.** LGD has no habitation names (79,395 habitations against 12,525 village panchayats), and only 26% of TN place names in OSM have a Tamil name.
- **Speech limits.** Saaras sometimes returns another script for short Tamil words. Elderly, rural and noisy phone speech is untested. Phone audio is 8 kHz.
- **Cost per call** (STT seconds plus TTS characters) needs a funder: government, CSR, or a civic body paying per resolved complaint.
- **Political sensitivity.** Scheme names change with governments (the research found the older scheme names are no longer current). The agent must not take sides or promise outcomes.
- **Abuse.** Mass or fake complaints in someone else's name. OTP, cooldowns and the mandate record reduce it; they don't remove it.

## 4. What it opens
- **Access:** people who can't type, read English or navigate OTP portals can file a proper complaint by speaking Tamil.
- **Better complaints for offices:** the right department, the place in the caller's words plus a ward, a formal bilingual petition, duplicates grouped with a supporter count. Less re-work at the desk.
- **Accountability data:** SLA timers and outcomes per office and ward give a public dashboard of what gets fixed and how fast. This only works with partner consent and care.
- **A civic data asset:** the channel registry, field contracts and Tamil gazetteer are useful on their own, and few others have them.
- **Partnerships:** a corporation could use the studio as its own intake desk (the same product, run by the office).

## 5. Reusable concepts if not this app
| Concept built here | Other uses |
|---|---|
| Tamil/Tanglish voice intake with read-back and a two-step spoken seal | Bank or insurance claims, hospital appointment and triage lines, scheme applications (e-Sevai), FIR pre-drafting for police help desks |
| Channel-contract-driven slot filling (ask only what the destination needs) | Any form-filling-by-voice: KYC help, ration card or pension applications, court e-filing assistance |
| Gazetteer and Tamil place resolution | Delivery and logistics address capture, ambulance and 108 dispatch support, field-survey apps, agriculture advisories by village |
| Post-call engine (outbox, honest states, SLA, escalation, receipt parsing) | Customer-support ticket routing, RTI request tracking, vendor complaint desks |
| Hazard detection with word boundaries (P0 interrupt) | Safety screening in any voice line: electricity, gas, disaster helplines |
| Studio (overview, per-turn review, promote to golden case, canary releases) | A general voice-agent operations console for any Indian-language voice bot |
| Live-call harness and "90% gold" acceptance | QA for any team building on Sarvam or similar speech APIs |

## 6. Pending, item by item
| Item | Present? | What's missing |
|---|---|---|
| Configurable semantic VAD | **Partly.** Wait times per answer type and backchannel words are in YAML; end of turn is a rule-based guess | A model-based turn detector, live tuning from the studio, A/B by revision, and measured false and missed cut-ins on real audio |
| Barge-in | **Yes in code** (epoch cancel, playback flush); build 4 failed it live (L17) | Live re-test; sensitivity setting; "agent can't be interrupted during the P0 script" rule |
| Backchanneling | **Ignores** listener words (ம்ம், சரி, aama) | The agent producing its own short acknowledgements; tuning per dialect |
| Other agent controls (silence nudges, max call length, end call, transfer, mute) | end_call and voice handoff added in build 5 | Silence nudge and hang-up rules, max call length, mute tool, and all of them editable in the studio |
| UI revamp | Mockup done (26 screens) | Port to the app on real APIs (W8) |
| Analytics from the providers we use (WER etc.) | No | W7: WER and CER on a labelled set; Sarvam usage reconciliation; confidence per turn stored |
| Right data points by voice and hybrid | No | W2 |
| Post-call | Partly, and not honest yet | W4, W5 |
| Validation (channel contracts, data) | 4 full contracts | All routes' contracts; nightly change checks (W1) |
| Endpoints | Session and studio only | `/v1/cases`, status, partner webhooks, OpenAPI (W6) |
| Deployment | Docker only | W6 |
| Testing | Unit, golden text, simulated callers | Real-audio replay in CI, per-district routing tests, load (50 parallel calls), soak, browser end-to-end, chaos (provider down), live-call protocol each release |

## 7. Other states
What carries over unchanged:
- the engine (turns, safety, post-call, studio);
- the LGD-based hierarchy (LGD is national);
- CPGRAMS as a national fallback;
- the method (research → data pack → contract-driven intake).

What each state needs:
1. **Language:** Sarvam's docs list Saaras v4 speech-to-text for 22 Indian languages plus English, and Bulbul speech for 11 languages, so speech-to-text is wider than voice output. Each state needs its own dialect lexicon, issue vocabulary and backchannels, spoken lines written by a native speaker, its own read-back and confirmation words, and a labelled audio test set for WER. A low-resource dialect could need a different provider.
2. **Government data:** its own channel registry (CM helpline, the urban and rural departments, utilities), field contracts, local-body hierarchy and ward polygons, and its scheme names. This is roughly the same research as Tamil Nadu, from zero.
3. **Rules:** the state's IT and grievance policies, and whether email filing with a mandate is acceptable there.

Effort: the engine is maybe 10–20% new work per state; the data and language layer is most of the cost. The research notes here are the template. A state is "ready" when its data pack passes the same gates (every local body resolves to a stored channel; WER and routing thresholds met on its own test set).

## 8. Suggested order from here
1. **Round 2 (30 Nov):** submit honestly. Present the voice loop as a working prototype, with the research and the studio design as the product plan.
2. **Iteration 6:** W1 (load the data packs), W2 (contract-driven intake), W3 (location pipeline) and W4 (post-call engine on a test mail server), plus a live rerun of the 10 calls.
3. **Iteration 7:** W6 platform and API, W7 measurement, W8 studio port.
4. **Pilot:** one corporation (W5), then W9 review, then a public launch.
