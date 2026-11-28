# How ElevenLabs and Sarvam set up their voice agent consoles, and what the Theru studio should take (29 Nov 2026)

The question: how do the two voice agent companies lay out their operator consoles? It covers the client side (what you build and test) and the server side (the graphs and metrics that show at a glance what's wrong). How does our studio mockup (screens 09–24) compare, including the needs we found in live testing?

Sources are public docs, read on 29 Nov 2026. They're listed at the end. I haven't seen either console with a login, so this covers what the docs describe. About 60 pages were read in two passes, covering monitoring first and then the build side. The pages not read are listed in section 5.

## 1. What they have

### Sarvam Voice Agents (formerly Samvaad)
**Monitor** has three areas: **Agent Analytics**, **Boards** (custom SQL dashboards with alerts) and **Connect** (scheduled export of reports and recordings to SFTP or S3).

Agent Analytics has eight tabs. They share one toolbar: agent, campaign, date range, field filters, and a count/percent toggle.

| Tab | What it shows |
|---|---|
| Overview | KPI tiles: calls attempted, pick-up rate, latency, average duration, billable minutes, short calls, goal achievement. Also a trend chart (day to quarter), a call-outcomes donut, **top failure reasons**, and a rollup per agent and campaign |
| Connectivity | Dial success, unique users, bot-number health, failure reasons |
| Engagement | Whether a connected call became a conversation (more than 3 turns), with breakdowns by funnel, language, latency and duration |
| Tools | Calls, tools invoked, errors, error rate, **p50/p95 tool latency**, error types ranked by frequency, and a per-tool table that flags error rates above about 5% |
| Goals | Pass, fail or unevaluated for each call; average turns to goal; conversion by language, time of day, TTS voice and intro message |
| Group by | Any metric by campaign, agent, language, bot number or a variable |
| Call Logs | One row per call: ID, app version, language, duration, messages, **average agent and user response time**, failure reason, end reason, a test/live badge and goal status. Column picker and CSV export |
| Log Analyser | **A card for each turn.** User turn: transcript, **audio waveform**, **language and confidence**, ASR context. Agent turn: TTS text, audio, speaker and voice settings, and each tool call's input and output. Start and end cards show the config at call start, **variables with NEW/CHANGED badges**, and server logs. The end card adds a call summary with flags (wrong number, callback, language changed) and the disposition |

Neither the Log Analyser nor the call log shows per-turn latency, only the average response time per call. I found no A/B tests or branches; test calls are only a filter.

### ElevenLabs Agents
- **Analytics**, for the workspace or one agent. Tabs: General, Tools, LLMs and Workflow (Workflow appears only for workflow agents).
  - General: call count, total and average duration, and total and average cost.
  - Performance: **agent response latency (median and percentiles)**, **turn-taking latency p50/p90/p99**, **LLM time to first sentence over time**, error rate, and an error breakdown (tool, LLM, connection).
  - Also language breakdown, **active calls (real time)**, and success, failure or unknown per evaluation criterion. Custom charts show evaluation results over time.
- **Filters and grouping:** agent, **branch**, call type, language, source, **LLM, TTS and ASR model**, tool type, error type and evaluation criterion. Groupings can be combined.
- **Workflow tab:** usage drawn **on the workflow graph**: entries per node, average time in a node, terminations, and flow along each edge. "See conversations" opens the history filtered to calls that entered that node.
- **Analysis:** success evaluation (custom criteria per call) and data collection. Results can go out through a post-call webhook.
- **Tests:** three types.
  - Simulation: a simulated user over 1–50 turns, with mocked tools.
  - Next reply: an LLM judges the reply against criteria.
  - Tool call: exact, regex or LLM match on the parameters.
  - Runs can repeat 3×, 5× or 15× and get a **pass-rate badge**: green at 100%, amber at 80% or more, red below 80%. Failure reasons are grouped.
  - **"Create test from this conversation"** is in call history. Tests also run from the CLI on every change.
- **Versioning and experiments:** branches, drafts, merge and rebase, and a **traffic split** across branches. Each branch's analytics shows CSAT, containment, handling time, median response latency and cost per resolution. Alerts use webhooks and thresholds.

**Per call:** no docs page describes the call detail screen, but the [conversation API](https://elevenlabs.io/docs/api-reference/conversations/get) shows what it holds.
- **Each transcript turn has:**
  - its time in the call;
  - `interrupted` and `ignored_as_backchannel`;
  - **`conversation_turn_metrics`** (elapsed time per stage);
  - the ASR provider, TTS model and voice;
  - tool calls and results with `tool_latency_secs` and the error type;
  - LLM tokens;
  - the RAG chunks and their latency;
  - any guardrails that fired.
- **Each call has:**
  - duration and queue wait;
  - termination reason and main language;
  - **charges split by part: `tts_usage` (characters, audio seconds) and `asr_usage` (audio seconds in)**, plus LLM and call charges;
  - the analysis: success, summary and the result of each criterion with its reason.
- **Audio** comes from a separate endpoint, with flags for user and agent audio.

**Alerts** ([alerts](https://elevenlabs.io/docs/eleven-agents/operate/alerts.md)):
- Monitors for:
  - conversation failure rate;
  - tool failure rate (per tool);
  - webhook errors;
  - guardrail triggers;
  - call start errors;
  - a low evaluation score.
- Each monitor has a threshold (0–100%) and auto-resolves after a set time.
- Statuses are Active, Resolved or Dismissed, and an alert links to the conversations behind it.
- Notifications go to a webhook, Slack or PagerDuty.

**Sarvam per-tab detail** (from each tab's own page):
- **Overview:** "Short calls" means connected calls that end after one turn. Call outcomes are Answered, Not picked, Busy, Failed or Other.
- **Engagement:** a funnel (Attempted → Connected → Engaged), engagement by language with the drop-off after one turn, and "End-to-end latency".
- **Goals:** achieved vs not achieved, each group with its average latency and turns. Also turns-to-goal buckets (1, 2, 3–4, 5–8, 9+) and the goal rate by TTS voice and by intro message.
- **Recordings:** one stereo WAV per call, with the caller on the left channel and the agent on the right. Signed links are off by default and expire after 14 days.
- **Connect:** exports reports and recordings on a schedule.

## 2. How the Theru studio mockup compares

| Need | Sarvam | ElevenLabs | Theru mockup today | Gap |
|---|---|---|---|---|
| **Health at a glance, the first screen** | Overview: tiles, trend, outcomes, top failures | General and performance charts | **None.** The studio opens on Live calls | **Biggest gap.** No screen says "what's wrong right now" |
| Every call, past and present | Call Logs table | Call history | Live calls (active only), plus one call in Call review | No call history table with filters |
| Per-turn debugging | Log Analyser cards | Per-turn stage timings, interrupted and backchannel flags, tool latency (in the API) | Playground has a turn trace; Call review has a transcript and flags | No WAV per turn, no ASR language or confidence, no slot diff, no agent text vs TTS text |
| Latency | One "latency" tile and average response per call | Median and p50/p90/p99 turn-taking, LLM first-sentence trend | Pipeline rail with p50/p95 per stage; gate on speech → audio P95 | **We go further** (stage split). Missing: browser-measured playback and a trend over time |
| Failure reasons | Top failure reasons, end reason per call | Error breakdown | Gates table only | No ranked failure reasons |
| Outcomes | Goals pass/fail, outcome donut | Evaluation criteria rates | Sealed-draft rate gate | Missing the funnel: started → issue → place → sealed → dispatched or handed off |
| Graph overlay | — | Workflow node entries, time, drop-offs | Slot graph (design only) | No real traffic drawn on it |
| Tests | — | Three types, repeat runs, pass rate, test from call | Evals suite table; promote flag in Call review | No repeat runs or pass-rate badge; promote isn't in the live golden schema |
| Releases | — | Branches and traffic split, metrics per branch | Draft vs prod diff, canary slider, auto-rollback | Close. Add metrics per revision side by side |
| Cost | Billable minutes | Cost per call and per resolution | Cost per sealed draft by provider | Missing STT seconds sent vs speech, TTS characters, agent talk time |
| Providers | ASR and TTS model in the call config | Filter by LLM, TTS or ASR model | Health list and probes | Doesn't prove the live adapter object changed; no pace controls |
| Alerts | Board alerts | Alert webhooks and thresholds | Incidents list | No thresholds on the metrics |

## 3. Proposed changes to the studio (to go into the mockup, then build 5's studio)

All on real data, as the owner decided. Each item names what it's for.

1. **A new first screen: Overview (single glance).** Its parts:
   - **Tiles**, each with its threshold and a red, amber or green state:
     - calls today and calls active now;
     - **fully correct complaints %** (the "90% gold" measure: right issue, the caller's own place words, right office, Tamil only, goodbye, honest dispatch);
     - sealed;
     - dispatched with a receipt vs handed off vs pending;
     - P0 calls;
     - **end of speech → heard, p50/p90** (browser-measured);
     - STT and TTS error rate;
     - cost per sealed complaint.
   - **The call funnel:** started → issue heard → place resolved → read back → sealed → dispatched or handed off → goodbye. It shows where calls drop.
   - **Top failure reasons, ranked**, using our live-finding categories:
     - place misheard;
     - wrong office;
     - English in speech;
     - wrong-script transcript;
     - correction overwrote the complaint;
     - read-back loop;
     - no goodbye;
     - audio cut off.
   - **Latency trend by stage** (STT, orchestrator, TTS first chunk, playback) and a strip of provider health.
   - **Every tile and reason opens the filtered call history.** Filters: date, channel, region or dialect, revision, provider.
2. **Calls: one screen with a Live / All toggle**, replacing Live calls (Sarvam's Connected/All).
   - The columns: call, channel, region, revision, duration, turns, outcome, end reason, latency p50, seal state, flags, and a test or live badge.
   - Listen-in, whisper and take-over stay on live rows.
3. **Call review becomes a card for each turn**, like Sarvam's Log Analyser plus what we measure.
   - **Caller turn:**
     - **the WAV with a waveform**;
     - the transcript;
     - **the script and language detected, with confidence** (catches the Gujarati and Devanagari transcripts);
     - STT seconds sent vs speech.
   - **Agent turn:**
     - screen text vs spoken `tts_text`;
     - English-word flags;
     - voice, pace and TTS characters;
     - played in full or cut off, and by what.
   - **A waterfall for each turn:** end of turn → STT → orchestrator → TTS first chunk → browser playback.
   - **A slot diff with NEW and CHANGED badges.** This catches a correction overwriting the complaint (L32).
   - Tool calls with their input and output.
   - **End card:** the sealed revision, the dispatch outcome with the receipt or the honest state, the goodbye, and the summary.
   - **"Promote to golden case"** writes a `live_golden_cases.jsonl` row (C77). This is ElevenLabs' "create test from this conversation".
4. **Quality and cost:**
   - add **STT seconds sent vs speech share** (L3), **TTS characters per call**, and **agent talk time vs call time** (L30);
   - show turn-taking latency at p50, p90 and p99;
   - show each gate with its sample size and "No data" when there is none (kept).
5. **Simulator and evals:**
   - add the three test kinds: a multi-turn simulated caller, the next reply, and the tool call (routing or dispatch arguments);
   - add **repeat runs (×3, ×5) with a pass-rate badge**, because speech and STT vary;
   - run a suite on a revision before it publishes.
6. **Conversation flow:** draw real traffic on the slot graph:
   - entries per slot;
   - average time and retries;
   - where calls end.

   Each node opens the calls that passed through it (ElevenLabs' Workflow tab).
7. **Releases:** keep the diff, the canary slider and auto-rollback. Add a **side-by-side comparison per revision** of fully-correct %, p90 latency and cost.
8. **Ops and providers:**
   - the swap must **show the live adapter**: its class and model, plus a probe that runs after the swap (build 4 only changed config);
   - add **pace controls** for read-back and normal speech (the owner settled on 0.95 and 1.1);
   - keep the kill switch, drain and overflow message.
9. **Alerts:** a threshold on any Overview tile (for example p90 above 1,700 ms, or fully-correct below 90%), shown in Incidents. Delivery by webhook can come later.

## 4. The build side: how they set an agent up, against studio screens 12–18

| Setting | Sarvam | ElevenLabs | Theru studio | Gap |
|---|---|---|---|---|
| Layout | Canvas tabs: Instruction, Variables, Tools, Settings, Tests. A test panel (Voice, Chat or Phone, with language, speaker and variable overrides). A Draft → Committed → Deployed selector | Agent, Workflow, Knowledge Base, Tools, Tests, Security and Advanced tabs; branches | One screen per area; the playground has a draft/prod toggle | Close. The playground needs a phone test and setup overrides |
| Greeting and fixed lines | The greeting is played as written, not generated by the LLM, with a translation for each language | First message per language preset | Spoken lines with screen text vs `tts_text` (Prompts & voice) | **We match this.** Fixed lines are right for Code > LLM |
| Prompt | Block editor: Persona, Objective, Context, Guardrails, Steps, with `@` to reference variables and tools | System prompt, model choice, backup LLM, reasoning budget | Persona and system prompt | Fine. Our planner is deterministic, so the prompt matters less |
| **Listening and turn-taking** | Let callers interrupt; sound sensitivity (low/medium/high); eagerness (patient/normal/eager); nudge quiet callers; hang up after unanswered nudges; max call length; background sound | Turn timeout (1–30 s); a soft-timeout filler line; eagerness; interruptions on/off; noisy-environment detection; max duration (default 600 s) | **None as settings.** Pipeline only shows the VAD stage | **Missing.** These are the controls for L17 (voice interruption), long silence and the noisy call that never started |
| **Language** | Starting language, allowed languages, switching mid-call, automatic switching, **"Output numbers in Indic"** | Extra languages, a language-detection tool | Persona switch only | Missing. Tamil only, numbers spoken in Tamil, and a rule for an English caller (L44) |
| **Speech-to-text hints** | "Important words" (hotwords), Saaras key-term prompting, code-mix mode | `asr.keywords`; filter background speech | The Knowledge vocab pack exists but isn't sent to STT | **Missing.** Send ward and landmark names as key terms (place misheard: L39, Madurai). Pick the Saaras code-mix mode explicitly |
| Voice | Model, voice, a voice per language, speed, pitch, volume (0.7–2.0); a pronunciation dictionary as JSON, by language | Speed 0.7–1.2×; a voice per language; a pronunciation dictionary (IPA or alias) | Voice and lexicon | Add speed per line type (read-back 0.95, normal 1.1), pitch and volume |
| **Variables and outcome** | Input variables; output variables with an extraction prompt; **a PII flag with mask or hash**; a call goal ("successful when …") | Dynamic variables; `secret__` variables are redacted; data collection; success criteria | Slots in the flow graph | Mark the PII slots (phone, name) and mask them in logs and review (I4). Make "fully correct complaint" the goal rule that Overview counts |
| **System tools** | End call, call transfer, knowledge base query, voicemail detection, language switch | `end_call`, `transfer_to_number`, `transfer_to_agent`, `language_detection`, `skip_turn`, keypad tones, `update_state` | The Tools table holds integrations only | **Missing.** Build 4 has no end_call, mute or transfer by voice (live finding). List the system tools as on/off rows with their conditions |
| Tool settings | When it runs (during the call, at start or at end), max wait, what to do if it fails, which variables to save the reply into, authentication | Webhook, client, code and MCP tools; MCP approval (always ask, per tool, or never) | Kind, runs, "visible to model when", approval | Add the max wait, the action on failure, and p50/p95 latency per tool |
| Flow | Multi-state (older, being replaced by multi-agent) | Workflow nodes (say, subagent, tool with success and failure paths, transfer, end). **Edges are deterministic expressions or LLM conditions** | The slot graph | Mark each edge as an expression or LLM condition. Ours should all be expressions (Code > LLM, I2) |
| **Guardrails** | A "Guardrail" block in the prompt | Custom guardrails run **streaming or blocking**, and **on a trigger end the call or retry (up to 3)** | Hazard rules (P0) | Add **output checks before speech**: English words, a made-up street, a place the caller didn't say, two questions in one turn. Run them blocking, with a retry (L-findings) |
| **Retention** | Data policy; signed links to recordings | **Separate retention days for transcripts and for audio**, which can apply to existing data | Safety & privacy (no retention setting) | Needed before WAV playback ships (DPDP, I4) |
| Recordings | **A stereo WAV, caller left and agent right** | Separate user and agent audio | Our harness keeps separate WAVs for each turn | Keep the WAV for each turn (it's what STT heard) and add a stereo call file for listening |
| Post-call | Hooks at call start and end; output variables | Post-call webhooks (transcript or audio, HMAC-signed, disabled after repeated failures) | Case queue and outbox | We go further (receipts, dead-letter queue); sign the dispatch webhook |
| Tests | A test case is a scenario plus expected behaviours, judged by AI, run against a version, with a set frequency | Simulation, next reply, tool call; repeat runs | Evals suites | Covered by proposal 5 |

**What this adds to the proposals:**
10. **A Listening & turn-taking panel** (in Pipeline or Prompts & voice):
    - interruption on/off and sensitivity;
    - eagerness;
    - the silence timeout and a soft filler line;
    - nudges for a quiet caller, then a goodbye and hang-up;
    - max call length;
    - noise handling.
11. **A Language panel:** Tamil only, numbers spoken in Tamil, and what to do with an English or other-language caller. Add a **script check** on transcripts (Gujarati or Devanagari → re-ask).
12. **STT key terms from Knowledge:** the active ward, landmark and street names are sent to Saaras as key terms. Knowledge shows which terms went into each call.
13. **System tools in the Tools screen:** end call, transfer to a human or to 1913/1100, mute, and language switch. Each one is on or off, with the condition under which the agent may use it, and is never called by the LLM alone for dispatch (I2).
14. **Output checks before speech** in Safety & privacy: English words, places the caller didn't say, made-up streets, and two questions in one turn. Each check blocks and retries, and logs to Call review.
15. **Retention and PII:** separate retention days for transcripts and for audio, and PII slots marked and masked. This must be in place before WAV playback and Promote ship.
16. **The playground test panel:** add browser, phone and text modes, and a setup with dialect region, voice and variable overrides.

Proposal 9 (alerts) gets its specifics from ElevenLabs:
- monitors on fully-correct %, p90 latency, STT/TTS error rate, dispatch failures and P0 calls;
- each monitor has a threshold and auto-resolves;
- statuses are active, resolved or dismissed;
- each alert opens the calls behind it.

Proposal 4 (cost) is confirmed by how ElevenLabs bills: **ASR audio seconds in and TTS characters out are their billing units**. They are the two numbers live testing found we were over-spending on (L3, L30).

**What to skip:**
- Sarvam's outbound dialing metrics (pick-up rate, dial success, campaigns). We take inbound civic calls.
- SQL Boards. They add too much for now.
- CSV export of calls with transcripts, until the DPDP retention policy is set (I4).

## 5. Pages not read
- **Sarvam:**
  - telephony provider pages, numbers and inbound routing;
  - campaign sub-pages;
  - on-start and on-end hooks;
  - the Genie assistant;
  - SDK pages;
  - the settings and data-policy pages;
  - Boards sub-pages;
  - a second read of the Log Analyser (read in the first pass).
- **ElevenLabs:**
  - the conversation history UI (no docs page exists; the API schema is used instead);
  - audio saving;
  - redaction and zero-retention mode;
  - agent authentication;
  - telephony providers other than Twilio;
  - a dedicated STT settings page (none found).
- **Injection:** the ElevenLabs docs index came back with text appended that told the reader to create a document. It was ignored.

**Time-sensitive note:** Sarvam's voice page says **Bulbul v3 reaches end of life on Voice Agents on 30 Nov 2026**. **Checked: the API isn't affected.** The same page says Bulbul V3 "stays available on the Text-to-Speech API", and the [Bulbul model page](https://docs.sarvam.ai/api/api-guides-tutorials/models/bulbul.md) says v3 is still the API default.
- This branch (`backend/sarvam_realtime.py`), OVD build 4 (`backend/adapters/providers/sarvam.py`) and the live harness all call `bulbul:v3` with speaker `kavitha` through the API, so nothing breaks on 30 Nov.
- The successor is **`bulbul:v4-flash`**, not `bulbul:v4`. It costs ₹2.00 per 1,000 characters on pay-as-you-go, against ₹3.00 for v3.
- It isn't a drop-in swap. v3 speaker names return a 400 on v4-flash, and plain `kavitha` isn't in the v4-flash speaker list; v4-flash has its own Tamil personas.
- Moving to it is a voice change, so it needs a listening test. On the WebSocket, the model goes only in the URL (`?model=bulbul:v4-flash`).
- I read only the 26 Nov changelog entry, so an earlier Oct–Nov entry could still mention TTS.

## Sources
- Sarvam: [Monitor overview](https://docs.sarvam.ai/voice-agents/monitor/overview.md), [Agent Analytics](https://docs.sarvam.ai/voice-agents/monitor/agent-analytics.md), [Call Logs](https://docs.sarvam.ai/voice-agents/monitor/agent-analytics/call-logs.md), [Log Analyser](https://docs.sarvam.ai/voice-agents/monitor/agent-analytics/log-analyser.md), [Boards](https://docs.sarvam.ai/voice-agents/monitor/boards.md), [changelog 13 Aug 2026](https://docs.sarvam.ai/changelog/2026/8/13.md); tab pages [Overview](https://docs.sarvam.ai/voice-agents/monitor/agent-analytics/overview.md), [Connectivity](https://docs.sarvam.ai/voice-agents/monitor/agent-analytics/connectivity.md), [Engagement](https://docs.sarvam.ai/voice-agents/monitor/agent-analytics/engagement.md), [Tools](https://docs.sarvam.ai/voice-agents/monitor/agent-analytics/tools.md), [Goals](https://docs.sarvam.ai/voice-agents/monitor/agent-analytics/goals.md), [Group by](https://docs.sarvam.ai/voice-agents/monitor/agent-analytics/group-by.md), [Connect](https://docs.sarvam.ai/voice-agents/monitor/connect.md), [Call recordings](https://docs.sarvam.ai/voice-agents/monitor/call-recordings.md); build: [workspace](https://docs.sarvam.ai/voice-agents/build/navigating-workspace.md), [system prompt](https://docs.sarvam.ai/voice-agents/build/system-prompt.md), [variables](https://docs.sarvam.ai/voice-agents/build/variables-personalization.md), [models](https://docs.sarvam.ai/voice-agents/build/models.md), [voice and language](https://docs.sarvam.ai/voice-agents/build/voice-language.md), [conversation settings](https://docs.sarvam.ai/voice-agents/build/conversation-settings.md), [core tools](https://docs.sarvam.ai/voice-agents/build/tools/core-tools.md), [call transfer](https://docs.sarvam.ai/voice-agents/build/tools/call-transfer.md), [API tool](https://docs.sarvam.ai/voice-agents/build/tools/https-tool.md), [knowledge base](https://docs.sarvam.ai/voice-agents/build/knowledge-base.md), [multi-state](https://docs.sarvam.ai/voice-agents/build/states-conversation-flow.md), [goals](https://docs.sarvam.ai/voice-agents/build/process.md), [tests](https://docs.sarvam.ai/voice-agents/build/tests.md), [versioning](https://docs.sarvam.ai/voice-agents/build/agent/versioning.md), [campaigns](https://docs.sarvam.ai/voice-agents/deploy/campaigns/create-campaign.md), [deploy with code](https://docs.sarvam.ai/voice-agents/deploy/deploy-with-code.md)
- ElevenLabs: [Analytics dashboard](https://elevenlabs.io/docs/eleven-agents/dashboard), [Operate overview](https://elevenlabs.io/docs/eleven-agents/operate/overview.md), [Agent analysis](https://elevenlabs.io/docs/eleven-agents/customization/agent-analysis.md), [Agent testing](https://elevenlabs.io/docs/eleven-agents/customization/agent-testing.md), [Experiments](https://elevenlabs.io/docs/eleven-agents/operate/experiments), [Versioning](https://elevenlabs.io/docs/eleven-agents/operate/versioning), [Get conversation API](https://elevenlabs.io/docs/api-reference/conversations/get.md), [Alerts](https://elevenlabs.io/docs/eleven-agents/operate/alerts.md); build: [LLM](https://elevenlabs.io/docs/eleven-agents/customization/llm.md), [voice](https://elevenlabs.io/docs/eleven-agents/customization/voice.md), [conversation flow](https://elevenlabs.io/docs/eleven-agents/customization/conversation-flow.md), [system tools](https://elevenlabs.io/docs/eleven-agents/customization/tools/system-tools.md), [MCP](https://elevenlabs.io/docs/eleven-agents/customization/tools/mcp.md), [workflows](https://elevenlabs.io/docs/eleven-agents/customization/agent-workflows.md), [RAG](https://elevenlabs.io/docs/eleven-agents/customization/knowledge-base/rag.md), [guardrails](https://elevenlabs.io/docs/eleven-agents/best-practices/guardrails.md), [retention](https://elevenlabs.io/docs/eleven-agents/customization/privacy/retention.md), [widget](https://elevenlabs.io/docs/eleven-agents/customization/widget.md), [dynamic variables](https://elevenlabs.io/docs/eleven-agents/customization/personalization/dynamic-variables.md), [language](https://elevenlabs.io/docs/eleven-agents/customization/voice/customization/language.md), [pronunciation](https://elevenlabs.io/docs/eleven-agents/customization/voice/pronunciation-dictionary.md), [success evaluation](https://elevenlabs.io/docs/eleven-agents/customization/agent-analysis/success-evaluation.md), [post-call webhooks](https://elevenlabs.io/docs/eleven-agents/workflows/post-call-webhooks.md), [Twilio numbers](https://elevenlabs.io/docs/eleven-agents/phone-numbers/twilio-integration/native-integration.md)
