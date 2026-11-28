import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { callLength, clock, ms, type Telemetry } from "./TelemetryPage";

const OUTCOMES: Record<string, string> = {
  no_draft: "No draft started",
  needs_location: "Location pending",
  needs_details: "Details pending",
  needs_confirmation: "Ready for review",
  cooldown: "Duplicate-request cooldown",
  safety: "Safety guidance",
};

export default function ConversationsPage() {
  const [params, setParams] = useSearchParams();
  const [data, setData] = useState<Telemetry | null>(null);
  const [error, setError] = useState(false);
  const [refresh, setRefresh] = useState(0);
  const selection = params.get("call") || "";
  useEffect(() => {
    const abort = new AbortController();
    const query = selection ? `?call_id=${encodeURIComponent(selection)}` : "";
    void fetch(`/api/telemetry/runs${query}`, { signal: abort.signal, cache: "no-store" })
      .then((response) => {
        if (!response.ok) throw new Error();
        return response.json();
      }).then((payload: Telemetry) => {
        setData(payload);
        setError(false);
      }).catch(() => { if (!abort.signal.aborted) setError(true); });
    return () => abort.abort();
  }, [selection, refresh]);

  const call = data?.selected_call;
  const analysis = call?.analysis;
  return <div className="nk-telemetry">
    <header className="nk-telemetry-header">
      <div>
        <h1>Conversations</h1>
        <p>Review what each call achieved and where the citizen needed more help.</p>
      </div>
      <div className="nk-telemetry-controls">
        <select className="nk-select" aria-label="Choose conversation" value={selection}
          onChange={(event) => setParams(event.target.value ? { call: event.target.value } : {}, { replace: true })}>
          <option value="">Latest conversation</option>
          {data?.calls.map((item) => <option key={item.id} value={item.id}>
            {clock.format(item.first_ts * 1000)} · {item.turn_count} turns
          </option>)}
        </select>
        <button type="button" className="nk-btn" onClick={() => setRefresh((revision) => revision + 1)}>Refresh</button>
      </div>
    </header>
    {error && <p role="status">Could not load this conversation. Try Refresh.</p>}
    {!data && !error && <p role="status">Loading conversations…</p>}
    {data && !call && <p>No recorded conversation for this selection.</p>}
    {call && analysis && <>
      <section className="nk-card nk-telemetry-panel" aria-labelledby="conversation-outcome">
        <h2 id="conversation-outcome">{OUTCOMES[analysis.outcome] || analysis.outcome}</h2>
        <p>{clock.format(call.first_ts * 1000)} IST · {callLength(call.duration_ms)}
          {call.build && ` · ${call.build}`}</p>
        <dl className="nk-outcome-list">
          <div><dt>Workflow turns</dt><dd>{analysis.workflow_turns}</dd></div>
          <div><dt>Replies started</dt><dd>{analysis.replies_played}</dd></div>
          <div><dt>Recorded interruptions</dt><dd>{analysis.interruptions}</dd></div>
          <div><dt>Provider errors or fallbacks</dt><dd>{analysis.provider_errors}</dd></div>
          <div><dt>Speech → playback P50</dt><dd>{ms(analysis.speech_to_playback.p50)}</dd></div>
          <div><dt>Speech → playback P95</dt><dd>{ms(analysis.speech_to_playback.p95)}</dd></div>
        </dl>
        <p>{analysis.speech_to_playback.count} turns measured from estimated speech end.</p>
        <div className="nk-grievance-actions">
          <Link to={`/telemetry?call=${call.id}`}>Inspect latency</Link>
          <Link to={`/traces?call=${call.id}`}>Inspect turn traces</Link>
        </div>
      </section>
      <section className="nk-card nk-telemetry-panel">
        <h2>Grievance progress</h2>
        <dl className="nk-outcome-list">
          <div><dt>Intent</dt><dd>{analysis.intent?.replace(/_/g, " ") || "—"}</dd></div>
          <div><dt>Destination</dt><dd>{analysis.destination?.replace(/_/g, " ") || "—"}</dd></div>
          <div><dt>Checks remaining</dt><dd>{analysis.checks_remaining ?? "—"}</dd></div>
          <div><dt>Review approved</dt><dd>{analysis.review_approved ? "Recorded" : "—"}</dd></div>
          <div><dt>Saved to My requests</dt><dd>{analysis.draft_saved ? "Recorded" : "—"}</dd></div>
        </dl>
        <p>Approval or a saved draft does not establish agency filing.</p>
      </section>
      <section className="nk-card nk-telemetry-panel">
        <h2>Sentiment cues and usage</h2>
        <dl className="nk-outcome-list">
          <div><dt>Positive</dt><dd>{analysis.sentiment.positive_cue}</dd></div>
          <div><dt>Frustration</dt><dd>{analysis.sentiment.frustration_cue}</dd></div>
          <div><dt>Mixed</dt><dd>{analysis.sentiment.mixed}</dd></div>
          <div><dt>Turns without a recorded cue</dt><dd>{analysis.sentiment_unscored}</dd></div>
        </dl>
        <p>Counts reflect explicit Tamil and English words matched during the turn. The page uses redacted events and keeps uncertain sentiment unscored.</p>
        <p>{(analysis.usage.recorded_audio_ms / 1000).toFixed(1)} s estimated uploaded audio · {analysis.usage.submitted_chars} TTS characters · {analysis.usage.prompt_tokens} input and {analysis.usage.completion_tokens} output tokens logged.</p>
      </section>
    </>}
  </div>;
}
