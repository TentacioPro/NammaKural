# Iteration 6 prompt (paste into the agent working in the build-5 repository)

---

Continue as the engineering team for NammaKural. Build 5 passes its own gates: 51 tests, golden 35/35, live golden 20/20. The conversation shell is close to demo quality. **The value of the product is still missing underneath it:**
1. The agent asks a fixed list of questions, not what the destination needs.
2. Outside Chennai it only finds the district, assumes one local body per district, and sends every complaint to the CM Cell email. Kumbakonam isn't found at all.
3. After the seal:
   - delivery ignores the case's own channel;
   - sandbox modes invent `SBX-…` receipts and mark cases VERIFIED;
   - nothing is really sent;
   - no reply is read;
   - the citizen never hears back.

This iteration builds those three things, in order of return.

Read these first, in this order:
1. `reference/PRODUCT_READINESS.md`: where build 5 stands, workstreams W1–W9, limits.
2. `reference/research/tn-channels-by-district.md` and `tn-channels-draft.json`: 358 public channels. Covers all 38 Collectorates, 25 corporations, 133 municipal emails and 16 departments. Each row has `agent_use` = `submit_with_mandate` | `prefilled_handoff` | `tell_citizen`.
3. `reference/research/tn-intent-to-fields.md` and `tn-intent-routing-draft.json`: 17 intents × 5 area types → department → channels, plus field contracts for 19 channels.
4. `reference/research/tn-location-resolution.md`: the location pipeline, datasets and licences.
5. `golden/routing_golden_cases.jsonl` (new, 16 cases) and `golden/live_golden_cases.jsonl` (20, must stay green).

`AGENTS.md` (I1–I7, H1–H6) and `PRODUCT.md` still apply. Pay attention to these four:
- **I1:** never automate login, OTP or CAPTCHA.
- **I2:** code decides dispatch, never the model; two-step seal.
- **I3:** ask only what is needed.
- **I4:** no personal data, keys or recordings in the repo.

## Ownership this iteration (read before touching files)
- **You own** `backend/`, `config/`, `data/`, `eval/`, `tests/`, `golden/`, `harness/` and `docs/api/`.
- **A separate UI team owns `frontend/`.** It is porting the Theru studio (`design/nammakural-revamp.html`, 26 screens) and wiring it to the API below.
  - Do **not** edit `frontend/` except to keep it building.
  - Your API must match the **API contract** section exactly. Publish `docs/api/openapi.json` (generated from FastAPI) and keep it current; the UI team builds against it.
- If you must change a contract path or field, add a `docs/api/CHANGES.md` entry with the reason. Never break a path silently.

## How to work
1. **Red first.** `golden/routing_golden_cases.jsonl` must fail on build 5 before you change code; record that run. Each post-call state change needs a failing test first.
2. **Every claim has a source.** Each data row you load carries `source_url` and `checked_on` from the research. A row with `confirmed: false` may be shown to an operator, but the agent never uses it to send.
3. **Never build an address from a pattern.** Collectorate and commissioner emails come from the stored list only.
4. **Honesty rules (H1–H6) apply to states.** No state may claim more than the evidence shows.

## Milestone F: civic data packs (W1, the foundation; do this first)
Load the research into reviewed, versioned data under `data/packs/tn/v1/`, each file with a JSON Schema in `data/packs/schema/`:
- **`channels.json`:** merge the two research JSONs into **one registry with one id scheme**. Keep both old ids as `aliases`. Fields:
  - `id`, `level`, `district`, `local_body`, `department`;
  - `issue_types[]`, `channel_kind`, `address_or_url`;
  - `agent_use`, `open_without_login`;
  - `source_url`, `checked_on`, `confirmed`.
- **`intents.json`:** for each of the 17 intents:
  - keywords in Tamil, Tanglish and English;
  - `p0`;
  - routes per area type (gcc, corporation, municipality, town_panchayat, village_panchayat);
  - the hazard override.
- **`contracts.json`:** the field contract for each channel:
  - field name, required, kind, options, `pii`, source;
  - for email channels, the email template fields (subject, body sections, attachments).
- **`local_bodies.json`:**
  - all 38 districts;
  - all 25 corporations (Kumbakonam, Hosur, Tambaram, Avadi… are corporations);
  - the municipalities in the research list;
  - the town panchayat directorate zones.

  Each local body has a district, a type and Tamil and Latin names. **Remove the "one local body per district" assumption.**
- **`gazetteer.json`:** place entries with Tamil, Tanglish and English aliases, a sound-alike key, district, local body, and a ward only where a source gives it.
  - Seed it from `state_packs/tn.json`, the research and OSM where its licence allows (ODbL: keep attribution; no Google-derived data).
  - Generic words ("bus stand", "market", "temple") are never standalone aliases; they only match inside a known town.
- **Routing policy, in code, not in the prompt to the model.** Pick the most specific confirmed channel the agent may use, in this order:
  1. the P0 hazard route;
  2. the local body's own channel for the intent;
  3. the department's district or circle channel;
  4. the Collectorate email;
  5. CM Helpline 1100 as a prefilled handoff;
  6. CPGRAMS.

  Prefer `submit_with_mandate` over `prefilled_handoff` over `tell_citizen` at the same level. Record why the route was chosen (`route.reason`).
- **`eval/check_channel_contracts.py`:** fetch each `portal` row's public page (no login, no submit) and compare it with the stored field labels. Report changed, unreachable and OK; never fail the build on unreachable.
- *Done when:*
  - the schemas validate;
  - every corporation and Collectorate resolves to at least one `confirmed` channel;
  - a test proves no email address is built from a pattern (search the code for `collr` and `commr.` string building).

## Milestone G: post-call engine (W4, where the value is)
- **States**, as a `CaseStatus` enum with allowed transitions enforced in one place:

  ```
  DRAFT → SEALED → QUEUED → SENT → ACKNOWLEDGED → IN_PROGRESS → RESOLVED | REJECTED
  SEALED → HANDED_OFF   (citizen files: pre-filled form or a number to call)
  QUEUED/SENT → FAILED → (retry) | DLQ
  any open state → ESCALATED   (SLA breach: local body → Collectorate → CM Helpline handoff)
  ```

  Remove `VERIFIED`. `ACKNOWLEDGED` requires an `office_reference` taken from an office reply. **Sandbox and test sends stop at `SENT` with `sandbox: true`. They never invent a reference.**
- **Worker:**
  - a separate process (`python -m backend.post_call.worker`) reading a durable queue table;
  - exponential backoff, at most 5 attempts, then DLQ;
  - idempotency key = case + revision + channel;
  - safe to kill and restart.

  The turn handler and the WebSocket must not call `process_once`.
- **Delivery per case channel**, by `channel_kind` and `agent_use`:
  - **email** (`submit_with_mandate`): an SMTP adapter rendering the channel's email template, with the formal Tamil and English petition, the citizen mandate, photos and a reply-to tracking address that contains the case id.
    - Tests use a local SMTP server (`aiosmtpd`).
    - Real sending is **off** unless `OVD_DELIVERY_LIVE=1` and the channel row is `confirmed`.
    - Default recipients are rewritten to a sandbox address.
  - **prefilled_handoff**: build the citizen handoff (portal link, field-by-field copy text in Tamil, the CM Helpline number) and move to `HANDED_OFF`.
  - **tell_citizen**: the agent says the number and a one-line script; the case is `HANDED_OFF`.
- **Reply reading:**
  - an IMAP poller (behind config; tests use saved `.eml` fixtures you write);
  - it matches replies to cases by the tracking address or the case id in the subject;
  - it extracts an office reference with per-office patterns;
  - it moves the case to `ACKNOWLEDGED`, `IN_PROGRESS`, `RESOLVED` or `REJECTED`.

  An unmatched reply goes to an operator queue, never to a guess.
- **SLA and escalation:** each channel row has `sla_hours`. A scheduler moves breached cases to `ESCALATED` and queues the next level's message.
- **Citizen updates:**
  - a `CitizenNotifier` interface with SMS and WhatsApp adapters off by default and a fake for tests;
  - Tamil messages on SENT, HANDED_OFF, ACKNOWLEDGED, RESOLVED, REJECTED and ESCALATED;
  - only to a phone number confirmed by OTP (I2).
- **Duplicates:** group by intent + local body + about 100 m (or the same landmark) + 7 days. The case keeps its own petition and shows the supporter count.
- **Audit:** every transition writes an audit row: who or what, from, to, why, and the evidence id.
- *Done when:*
  - a sealed Coimbatore case goes QUEUED → SENT on the test SMTP server;
  - a fixture reply moves it to ACKNOWLEDGED with the office reference;
  - a 49-hour clock moves an unanswered case to ESCALATED;
  - killing the worker mid-send loses nothing and sends nothing twice;
  - no code path sets a reference the office didn't send.

## Milestone H: contract-driven intake (W2)
- After the intent and route are known, the next question comes from **the route's contract**:
  - ask each required field the case doesn't have yet;
  - never a field the route doesn't need;
  - never Aadhaar (I4).

  Examples:
  - an electricity bill or meter complaint asks for the service connection number;
  - ration asks which shop (the card number only if the channel needs it);
  - a pollution complaint offers a photo.
- **Hybrid input, all in the same session:**
  - typed text: `POST /v1/sessions/{id}/text`;
  - a location pin: WebSocket `location` message, and WhatsApp location share later;
  - a photo: `POST /v1/sessions/{id}/attachments` (exists; enforce type, size and the channel's limits);
  - an OTP-confirmed phone number.

  After **2 failed spoken tries** for a field, offer typing or the pin.
- The read-back covers the fields the channel needs, in the citizen's words, under 8 s of audio.
- *Done when:*
  - the routing golden cases' `ask.*` expectations pass;
  - each of the 17 intents in `eval/intake_replay.py` ends with every required field of its contract and no extra field.

## Milestone I: location pipeline (W3)
Build the pipeline in `reference/research/tn-location-resolution.md`:
1. Saaras key terms for each turn, from the narrowed gazetteer: at most 50 terms of 64 characters, updated mid-call.
2. The caller's place words go into `location_spoken`, which nothing else may overwrite.
3. Parse relative phrases ("back side", "pinnadi", "kitta", "opposite", "nth street").
4. Tamil and Latin forms plus a Tamil sound-alike key (ழ/ள/ல, ண/ன/ந, ற/ர, k/g-type pairs).
5. Narrow to the district first: said in this turn or earlier, or from a GPS pin.
6. Resolve to the local body. Find the ward from polygons where they exist (Chennai, Coimbatore, Tiruchirappalli); otherwise leave it unknown.
7. Commit only above a score threshold with a margin over the runner-up. Otherwise ask for one nearby landmark. After 2 failures, file at local-body or district level with `ward: null`.
8. Never write a street the caller didn't say.

*Done when:* the routing golden cases pass, and `eval/location_eval.py` reports local-body accuracy and ward accuracy on its test file (write 60+ synthetic utterances across at least 20 districts; public landmarks only).

## Milestone J: API and platform minimum (W6, what the UI needs)
- **Storage:** one repository layer with SQLite (dev) and Postgres (prod, `OVD_DATABASE_URL`). The production compose must use Postgres. Add migrations.
- **Auth:**
  - operator roles `viewer` / `operator` / `admin`, with bearer tokens from `OVD_OPS_TOKENS` (hashed) in dev and OIDC-ready;
  - every `/v1/studio/*` and `/v1/ops/*` route requires a role;
  - citizen routes use the session cookie plus phone OTP.
- **Implement the API contract below** and generate `docs/api/openapi.json`.
- Health and readiness endpoints; structured logs with no personal data; rate limits per phone number and per IP.

## Milestone K: measurement (W7, the minimum)
- **Per-turn record**, written by the server and returned by `GET /v1/calls/{id}/turns`:
  - stage timings (end of turn → STT → orchestrator → TTS first chunk → client playback start, from `playback_started`);
  - STT seconds sent and speech seconds;
  - TTS characters;
  - transcript script and confidence;
  - English-word count in `tts_text`;
  - interrupted or not;
  - slot changes (NEW / CHANGED).
- **`eval/wer.py`:** WER and CER for Tamil, Tanglish and English against a manifest `evals/asr/manifest.jsonl` (`audio_path`, `reference_text`, `region`, `channel`).
  - Normalise Tamil text (Unicode NFC, punctuation, numerals).
  - Report per region and per channel.
  - Ship it with synthetic examples only; the owner adds real labelled audio locally (I4).
- **Usage and cost:** count STT seconds and TTS characters per call, multiply by the configured price, and expose the result per call and per day.
- *Done when:* `GET /v1/overview` returns real numbers after a test run, and `eval/wer.py` runs on the synthetic manifest.

## API contract (frozen for the UI team)
All JSON. Times are ISO 8601 UTC. Lists use `?limit=&cursor=` and return `{items, next_cursor}`. Errors: `{error: {code, message}}`. Personal fields (phone, name) are masked unless the caller has the `admin` role and the case's retention allows it.

| Method | Path | Returns |
|---|---|---|
| GET | `/v1/overview?range=today\|7d\|30d&channel=&district=&revision=` | tiles (`fully_correct_pct`, `calls`, `live_calls`, `sealed`, `sent`, `handed_off`, `pending`, `p0_calls`, `latency_p50_ms`, `latency_p90_ms`, `provider_error_pct`, `cost_per_sealed_inr`, each with `threshold` and `state`), `funnel[]` (`step`, `count`), `failure_reasons[]` (`code`, `label`, `count`, `finding`), `latency_by_stage[]` (`stage`, `p50`, `p90`, `trend[7]`), `alerts[]` |
| GET | `/v1/calls?status=live\|all&filter=` | call rows: `id`, `channel`, `district`, `revision`, `started_at`, `duration_s`, `turns`, `outcome`, `end_reason`, `latency_p50_ms`, `flags[]`, `is_test` |
| GET | `/v1/calls/{id}` | call header: providers (live adapter class and model), pace, key-term count, case id |
| GET | `/v1/calls/{id}/turns` | per-turn records (Milestone K) |
| GET | `/v1/calls/{id}/turns/{n}/audio` | WAV for that caller turn: 404 when retention is 0 or consent is missing; `operator` role or above |
| POST | `/v1/calls/{id}/turns/{n}/flag` | `{note}` → flag id |
| POST | `/v1/calls/{id}/promote` | a golden case in the live golden schema (masked values) |
| POST | `/v1/calls/{id}/takeover`, `/handback`, `/whisper` | HITL (existing logic, new paths) |
| GET | `/v1/cases?status=&district=&channel=&sla=` | case rows: `id`, `intent`, `place_spoken`, `local_body`, `ward`, `route` (`channel_id`, `department`, `agent_use`, `reason`), `status`, `supporters`, `sla_due_at` |
| GET | `/v1/cases/{id}` | case: slots, petition (ta, en), route and evidence, contract check, mandate, attachments (metadata), transitions[], outbox attempts[] |
| POST | `/v1/cases/{id}/approve`, `/hold`, `/reroute` (`{channel_id, reason}`), `/resend` (DLQ) | updated case |
| GET | `/v1/cases/{id}/status` (citizen; session or OTP) | citizen-safe status in Tamil and English |
| GET | `/v1/pipeline` | stage health (last 24 h): `stage`, `provider`, `p50`, `p95`, `error_pct`, `fallback` |
| GET/PUT | `/v1/config/{domain}` (draft), GET `/v1/config/diff`, POST `/v1/config/publish` (`{canary_pct}`), POST `/v1/config/rollback/{rev}` | config domains incl. `turn` (interrupt, sensitivity, eagerness, silence, nudges, max length), `language`, `tts` (voice, `pace_readback`, `pace_normal`), `asr` (key-term source, max), `output_checks`, `retention`, `system_tools`, `alerts` |
| GET | `/v1/providers` / POST `/v1/providers/swap` (`{role, provider}`) | live adapter object class, model and probe result after a swap (**must swap the object, not only config**) |
| GET | `/v1/knowledge/channels`, `/v1/knowledge/local-bodies`, `/v1/knowledge/gazetteer?q=` | the data packs, read-only, with `source_url`, `checked_on`, `confirmed` |
| GET | `/v1/coverage` | per district: local bodies with a confirmed channel, wards known, departments mapped, mode |
| POST | `/v1/evals/run` (`{suite, revision, repeat}`), GET `/v1/evals/{run_id}` | per case: pass count / repeat, latency |
| GET | `/v1/alerts`, PUT `/v1/alerts/rules` | active and resolved alerts; rules with thresholds |
| WS | `/ws/voice/{session}` | existing, plus `location`, `playback_started`, `playback_finished`, `call_ended`, `route_update`, `ask` (next field and input mode: voice / type / pin / photo) |

## `routing_golden_cases.jsonl` schema
The same as `live_golden_cases.jsonl`, plus:

| Key | Meaning |
|---|---|
| `route.local_body~` | The chosen local body contains the substring |
| `route.local_body~any` | The chosen local body contains any of the substrings |
| `route.department~any` | The department contains any of the substrings |
| `route.agent_use_in` | `agent_use` is one of the values |
| `route.not_channel~` | No chosen channel id or address contains the substring |
| `route.level_in` | The chosen channel's level is one of the values |
| `ask.next_slot_in` | The next field asked is one of the values |
| `ask.never` | None of these fields is ever asked in the case |
| `slots.location_spoken~` | The verbatim place words contain the substring |

Unknown keys fail.

## Out of scope this iteration
- `frontend/` (the UI team).
- W5: real delivery partners. Live sending stays off.
- W9 beyond retention settings and masking.
- Ward polygons for cities without a published source.

## Acceptance
1. `routing_golden_cases.jsonl` 16/16. `live_golden_cases.jsonl` stays 20/20. Earlier golden cases still pass with `unchecked: 0`.
2. The Milestone F, G, H, I and K "done when" checks, each with a test id.
3. `docs/api/openapi.json` matches the contract table. A test calls every listed path with a role and gets a non-500 response.
4. `docker compose -f docker-compose.prod.yml up` runs the API, the worker and Postgres. Smoke test: one sealed case reaches SENT on the test SMTP server.
5. The per-criterion concept audit shows, per milestone, which criteria moved from untested to tested.

## Finish
Update LOG.md. Report, with raw output:
- the red and green runs of the routing golden cases;
- the location eval numbers;
- the post-call state-machine tests;
- WER on the synthetic manifest;
- the OpenAPI path count;
- the compose smoke test.

List anything you couldn't verify and why.

---
