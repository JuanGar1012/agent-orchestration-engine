import type { StepTrace } from "../api/client";
import { StatusBadge } from "./StatusBadge";

export function TraceTimeline({ traces }: { traces: StepTrace[] }) {
  return (
    <div className="space-y-4">
      {traces.map((trace) => (
        <article key={trace.id} className="rounded-panel border border-white/70 bg-white/85 p-5 shadow-panel">
          <div className="flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
            <div>
              <div className="text-xs uppercase tracking-[0.25em] text-pine/70">{trace.role_name}</div>
              <h3 className="mt-1 text-xl font-semibold">{trace.step_name}</h3>
              <p className="mt-1 text-sm text-slate">Attempt {trace.attempt} • {trace.duration_ms ?? 0} ms</p>
            </div>
            <StatusBadge status={trace.status} />
          </div>
          <div className="mt-4 grid gap-4 lg:grid-cols-3">
            <Panel title="Input" value={trace.input} />
            <Panel title="Output" value={trace.output} />
            <Panel title="State Delta" value={{ before: trace.state_before, after: trace.state_after }} />
          </div>
          {trace.error_text ? (
            <div className="mt-4 rounded-2xl bg-red-50 px-4 py-3 font-mono text-sm text-red-700">{trace.error_text}</div>
          ) : null}
        </article>
      ))}
    </div>
  );
}

function Panel({ title, value }: { title: string; value: unknown }) {
  return (
    <section className="rounded-2xl bg-mist/80 p-4">
      <div className="mb-2 text-xs uppercase tracking-[0.2em] text-pine/70">{title}</div>
      <pre className="overflow-x-auto whitespace-pre-wrap break-words font-mono text-xs text-slate">
        {JSON.stringify(value, null, 2)}
      </pre>
    </section>
  );
}
