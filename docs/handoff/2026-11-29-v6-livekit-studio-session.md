# Session handoff: v6 on LiveKit Agents, our own voice studio (29 Nov 2026)

Side session started from the product-direction session. It built v6 as a **new public repo**: https://github.com/TentacioPro/nammakural-studio (local `D:\nammakural-studio`). The state of that repo is in its `README.md` and `docs/STATE.md`. This file records what was decided, built, found and left open, for anyone resuming from this repo.

## 1. Decisions
- **Runtime: LiveKit Agents 1.9.0 over Pipecat (owner's choice).**
  - self-hosted `livekit-server` v1.9.4 in Docker;
  - Sarvam through `livekit-plugins-sarvam` (STT `saaras:v3` streaming, TTS `bulbul:v3` `kavitha`, LLM `sarvam-105b`);
  - Silero VAD.
- **Our own studio, not Dograh.** Dograh's post-call and ops patterns were copied as patterns (BSD-2, credited in `NOTICE`).
- **Two agents with different architectures, to prove the studio is generic:**
  - `civic-grievance` (`civic_flow`): build 5's civic core decides every reply in code. A `CodeOnlyLLM` raises if anything calls a model.
  - `helpline-guide` (`rag_llm`): an LLM writes the replies. Retrieval runs in code before each reply, and every sentence goes through a number check before speech.
- **No Tamil turn model exists:**
  - LiveKit's multilingual turn detector v0.4.1-intl has no `ta`;
  - Smart Turn v3's 23 languages have no Tamil.

  End of turn is therefore Sarvam's streaming endpointing plus LiveKit's 0.5 s minimum. Config validation rejects the LiveKit detector for `ta-*`.
- **Barge-in on VAD only** (`min_words: 0`). LiveKit's adaptive interruption needs LiveKit Cloud.

## 2. What was built (repo layout)
- `runtime/`:
  - a generic worker (`studio-runtime`, explicit dispatch);
  - the two agents;
  - a recorder that sends every event through build 5's PII firewall before it leaves the worker;
  - silence re-prompts (2 nudges, then a polite hang-up).
- `civic_core/`: build 5's core, minus its RMS VAD, regex end of turn, DSP, batch ASR and TTS adapters, which were deleted.
- `studio_api/` (FastAPI, SQLite WAL):
  - fail-closed hashed operator tokens (viewer, operator, admin) and a separate service token;
  - server-minted LiveKit tokens with a per-call frozen config snapshot;
  - versions and diffs;
  - a publish gate on eval runs;
  - calls and turns, evals with repeats, overview p50/p90;
  - cases, outbox, prompt replay, QA tags, audit;
  - blueprint coverage.
- `postcall/`, a separate process:
  - durable completion (lease token, per-step checkpoints, sweeper);
  - outbox with backoff, dead letter and admin retry;
  - receipts;
  - call status kept apart from disposition;
  - sampled QA with fixed tags.

  Sandbox delivery stops at `SENT` with no reference, and live delivery is refused because no adapter exists. There is no VERIFIED state.
- `studio/`: Theru-look single-page studio:
  - Overview, Agents (config editor, versions, gate, publish), Test (text + browser voice call), Calls, call review, Evals, Post-call, Blueprint coverage;
  - `/call`, a public citizen page.
- `evals/`: runner plus suites:
  - `civic_golden`: the 20 build 5 live cases plus 1 from a v6 voice run;
  - `civic_consent`: 6 cases;
  - `helpline`: 13 cases (retrieval, guard, live LLM).
- `scripts/`: `init_env.py` (random secrets into a git-ignored `.env`), `new_token.py`, `voice_probe.py`, `ui_check.py`.
- `coverage/assess.py` → `coverage.json`, with evidence per concept.
- CI: GitHub Actions runs pytest, the eval suites, a data-pack check and a non-root image build. It is green on `main`.

## 3. Evidence (all numbers from runs in this session)
- **Synthetic voice probe through the full stack.** A LiveKit participant speaks Sarvam TTS Tamil in another voice (`rahul`) and measures replies and barge-in on its own clock.
  - Agent audio stops **859 ms** (civic rev 3) and **828 ms** (helpline rev 2) after the caller starts talking over it. With `min_words: 1` it was 1828 / 3390 ms.
  - Server reply latency (LiveKit `e2e_latency`): p50 707 ms, p90 1359 ms over 28 agent turns. Civic is about 700 ms, of which 500 ms is the end-of-turn wait; helpline is 1.1–1.8 s. TTS first audio is about 250 ms.
  - The files are in `evidence/voice/` of the studio repo. Two early runs whose numbers were invalid because of bugs in the probe itself are in `superseded/`.
- **Evals inside the running studio:**
  - civic rev 3: golden 21/21 ×2, consent 6/6 ×2;
  - helpline rev 2: 13/13 ×2 with live LLM cases.

  Both were published through the gate. Revisions 2 and 3 were created through the studio API, which exercised versions → evals → gate → publish.
- **Tests and UI:**
  - 23 pytest;
  - UI: 13 screens × 1440/768/390 px, 0 console or page errors, 0 overflow, no junk text;
  - `impeccable detect --json` = `[]` on every rendered screen.
- **Coverage:** civic 47 V, helpline 42 V of 253 (build 5: 0). About 160 concepts are not assessed (shown as U).

## 4. Found by running it, and fixed
1. A decision payload's `kind` key collided with `Recorder.emit(kind, …)`, so every voice reply crashed in `llm_node`. Unit tests missed it; a regression test now covers it.
2. Sarvam returned no transcript for a lone 0.6 s "ஆமா". `high_vad_sensitivity: true` fixed it. `saaras:v4` (the only model that takes key terms) dropped it again, so rev 3 is back on v3.
3. Decisions reach the API before LiveKit adds the user message, so turns were attached one off. Ingest now pairs them.
4. Sarvam spellings the NLU missed: "தெருவிளக்கு" (joined), "2 நாளாய்", "ஆமாம்". The vocab pack and duration regex were extended, and golden and consent cases added.
5. "இல்ல இல்ல, மூணு நாளா எரியல" during the consent question was taken as a refusal and **wiped the call**. A refusal must now be a short answer, and up to 3 re-asks are allowed.
6. LiveKit can run `llm_node` twice for one message, so the civic agent now applies each message once.
7. `.gitignore` `data/` also matched `civic_core/assets/data/`, so a clean clone had no wards, districts or taxonomy. CI caught it; the rule is anchored to `/data/`, the files are committed (official channels only), and CI checks for them.
8. The DOM helper flattened only one level, so the nav rendered `[object HTMLDivElement]`. Caught by looking at screenshots; the UI check now fails on such text.
9. A golden case contained a phone-shaped number (`98412…`), replaced with all nines (I4).

## 5. Open (next session)
- **The civic seal has never completed by voice.** Sarvam hears the synthetic "உறுதி" as "உன்னோடி" / "உனதி". Next:
  - an owner call by voice in Chrome (studio → Agents → civic → Test → Start voice call);
  - WER per segment (Q6);
  - maybe a screen Confirm plus one spoken உறுதி, which I2 allows.
- **Not built yet:**
  - no caller audio recording (no LiveKit egress);
  - latency is the server clock only;
  - backchannels can interrupt in VAD mode;
  - no TURN or TLS (same-machine browsers only);
  - SQLite, not Postgres;
  - no public deploy.
- **Iteration 6 milestones F–K** (data packs, IMAP and SLA, contract intake, location, Postgres, WER) are not started on v6.
- **Round 2 (owner):**
  - the deck placeholders;
  - a demo video of ≤3 min (the studio voice test is the best demo path);
  - deploy;
  - the submission form.
- **Optional:** add `SARVAM_API_KEY` as a GitHub repo secret so CI runs the 3 live helpline LLM cases (they are skipped now, never counted as passed).

## 6. Addendum: civic agent end to end (same session, later)
Owner asked for the civic flow end to end: proper data collection and a grievance draft generator. Done in nammakural-studio commit `e895280`:
- **Live draft card on the caller's page** (LiveKit data topic `nk.card`): collected facts, what's missing, the confirmation count, and the sealed petition with Open portal / Call / Copy.
- **Screen controls over LiveKit RPC `nk.control`:** consent, confirm, and a type-instead box (same `llm_node` path as speech). A screen confirm counts at most once per draft revision; the other must be spoken (I2).
- **Seal near-misses are never counted.** Sarvam's "உன்னோடி" and "உனதி" for a synthetic "உறுதி" get a re-ask. "confirm", which Sarvam writes as "கன்ஃபார்ம்" every time, is an accepted second seal word. Casual yes-words never seal.
- **Petition generator `civic_core/draft.py`:** deterministic, bilingual Tamil + English.
  - It keeps the locality ("Tower Park Back Side, Anna Nagar"), normalises the duration ("ரெண்டு நாளா" → 2 days), and uses Tamil category names.
  - Nothing is invented: no ward unless resolved, and the complainant isn't collected.
  - It keeps the citizen's words as transcribed and shows how to submit: GCC portal + 1913, or CM Helpline 1100 / its portal / cmcell email.
  - It is stamped NOT SENT.
- **Tamil sound-alike fold in alias matching** (ழ/ள→ல, ண/ந→ன, ற→ர): Sarvam's "தெருவிழக்கு" now resolves to a streetlight complaint.
- **First civic call sealed by voice over LiveKit:**
  1. screen consent;
  2. spoken complaint;
  3. read-back;
  4. screen confirm;
  5. spoken உறுதி → SEALED;
  6. post-call → SENT (sandbox, no reference), disposition `sealed`.

  Evidence: `evidence/voice/voice-probe-civic-grievance-20261129-182337.json`. It took several runs: earlier ones failed on STT (consent word missed, place misheard, seal word misheard 4 times), and those runs drove the fixes above.
- **Evals:**
  - new `civic_e2e` suite, 6 cases;
  - civic rev 4 published through the gate: golden 22/22, consent 6/6, e2e 6/6, all ×2;
  - 24 pytest.
- **UI check:** drives the civic flow to a sealed petition in the browser (40 checks, 0 failures); impeccable `[]`.
- **Coverage:** civic 52 V (49 generic), up from 47.
- **Still open:** STT on short Tamil words (WER), a human call, deploy, and iteration 6 F–K.
