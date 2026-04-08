import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { api, type RunDetail } from "../api/client";
import { StatusBadge } from "../components/StatusBadge";

export function ExecutionPage() {
  const { runId = "" } = useParams();
  const [detail, setDetail] = useState<RunDetail | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      const result = await api.getRun(runId);
      if (!cancelled) {
        setDetail(result);
      }
    }
    load().catch(console.error);
    const timer = window.setInterval(() => load().catch(console.error), 3000);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, [runId]);

  async function approve() {
    await api.approveRun(runId, { reviewer: "local-operator", notes: "Approved from UI" });
    setDetail(await api.getRun(runId));
  }

  async function reject() {
    await api.rejectRun(runId, { reviewer: "local-operator", notes: "Rejected from UI" });
    setDetail(await api.getRun(runId));
  }

  if (!detail) {
    return <div className="rounded-panel bg-white/80 p-6 shadow-panel">Loading run...</div>;
  }

  const { run, traces, approval } = detail;

  return (
    <div className="grid gap-5 lg:grid-cols-[1.2fr_0.8fr]">
      <section className="rounded-panel border border-white/70 bg-white/85 p-6 shadow-panel">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-xs uppercase tracking-[0.3em] text-pine/70">Active execution</p>
            <h2 className="mt-3 text-2xl font-semibold">{run.id}</h2>
            <p className="mt-2 text-sm text-slate">Template: {run.template_id}</p>
          </div>
          <StatusBadge status={run.status} />
        </div>
        <div className="mt-6 grid gap-4 sm:grid-cols-2">
          <Card title="Current step" value={run.current_step_id ?? "None"} />
          <Card title="Trace count" value={String(traces.length)} />
          <Card title="Started" value={new Date(run.created_at).toLocaleString()} />
          <Card title="Updated" value={new Date(run.updated_at).toLocaleString()} />
        </div>
        <div className="mt-6 rounded-2xl bg-mist/80 p-4">
          <div className="text-xs uppercase tracking-[0.2em] text-pine/70">Shared state</div>
          <pre className="mt-2 overflow-x-auto whitespace-pre-wrap break-words font-mono text-xs text-slate">
            {JSON.stringify(run.state, null, 2)}
          </pre>
        </div>
        <Link to={`/runs/${runId}/trace`} className="mt-6 inline-flex rounded-full bg-ink px-5 py-3 text-sm font-semibold text-white">
          Open trace viewer
        </Link>
      </section>
      <aside className="space-y-5">
        <section className="rounded-panel border border-white/70 bg-white/85 p-6 shadow-panel">
          <p className="text-xs uppercase tracking-[0.3em] text-pine/70">Approval checkpoint</p>
          {approval ? (
            <>
              <h3 className="mt-3 text-xl font-semibold">{approval.step_id}</h3>
              <div className="mt-3"><StatusBadge status={approval.status} /></div>
              <p className="mt-3 text-sm text-slate">Requested {new Date(approval.requested_at).toLocaleString()}</p>
            </>
          ) : (
            <p className="mt-3 text-sm text-slate">No approval requested for this run.</p>
          )}
          {run.status === "waiting_approval" ? (
            <div className="mt-6 flex gap-3">
              <button className="rounded-full bg-pine px-4 py-3 text-sm font-semibold text-white" onClick={approve}>
                Approve
              </button>
              <button className="rounded-full bg-red-600 px-4 py-3 text-sm font-semibold text-white" onClick={reject}>
                Reject
              </button>
            </div>
          ) : null}
        </section>
        <section className="rounded-panel border border-white/70 bg-white/85 p-6 shadow-panel">
          <p className="text-xs uppercase tracking-[0.3em] text-pine/70">Recent steps</p>
          <div className="mt-4 space-y-3">
            {traces.slice(-4).reverse().map((trace) => (
              <div key={trace.id} className="rounded-2xl bg-mist/80 p-4">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <div className="text-sm font-semibold">{trace.step_name}</div>
                    <div className="text-xs text-slate">{trace.role_name} • attempt {trace.attempt}</div>
                  </div>
                  <StatusBadge status={trace.status} />
                </div>
              </div>
            ))}
          </div>
        </section>
      </aside>
    </div>
  );
}

function Card({ title, value }: { title: string; value: string }) {
  return (
    <div className="rounded-2xl bg-mist px-4 py-4">
      <div className="text-xs uppercase tracking-[0.2em] text-pine/70">{title}</div>
      <div className="mt-2 text-sm font-semibold">{value}</div>
    </div>
  );
}

