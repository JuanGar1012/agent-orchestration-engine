import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { api, type TraceView } from "../api/client";
import { StatusBadge } from "../components/StatusBadge";
import { TraceTimeline } from "../components/TraceTimeline";

export function TraceViewerPage() {
  const { runId = "" } = useParams();
  const [traceView, setTraceView] = useState<TraceView | null>(null);

  useEffect(() => {
    api.getTrace(runId).then(setTraceView).catch(console.error);
  }, [runId]);

  if (!traceView) {
    return <div className="rounded-panel bg-white/80 p-6 shadow-panel">Loading trace...</div>;
  }

  return (
    <div className="space-y-5">
      <section className="rounded-panel border border-white/70 bg-white/85 p-6 shadow-panel">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
          <div>
            <p className="text-xs uppercase tracking-[0.3em] text-pine/70">Trace viewer</p>
            <h2 className="mt-3 text-2xl font-semibold">Run {traceView.run.id}</h2>
            <p className="mt-2 text-sm text-slate">Current step: {traceView.run.current_step_id ?? "Completed"}</p>
          </div>
          <StatusBadge status={traceView.run.status} />
        </div>
        <div className="mt-5 rounded-2xl bg-mist/80 p-4">
          <div className="text-xs uppercase tracking-[0.2em] text-pine/70">Latest state delta</div>
          <pre className="mt-2 overflow-x-auto whitespace-pre-wrap break-words font-mono text-xs text-slate">
            {JSON.stringify(traceView.latest_state_delta, null, 2)}
          </pre>
        </div>
      </section>
      <TraceTimeline traces={traceView.traces} />
    </div>
  );
}

