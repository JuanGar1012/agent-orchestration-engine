import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { api, type RunSummary } from "../api/client";
import { StatusBadge } from "../components/StatusBadge";

export function RunHistoryPage() {
  const [runs, setRuns] = useState<RunSummary[]>([]);

  useEffect(() => {
    api.listRuns().then(setRuns).catch(console.error);
  }, []);

  return (
    <section className="rounded-panel border border-white/70 bg-white/85 p-6 shadow-panel">
      <p className="text-xs uppercase tracking-[0.3em] text-pine/70">Run history</p>
      <h2 className="mt-3 text-2xl font-semibold">Persisted workflow runs</h2>
      <div className="mt-6 overflow-hidden rounded-2xl border border-slate/10">
        <table className="min-w-full divide-y divide-slate/10 text-left text-sm">
          <thead className="bg-mist">
            <tr>
              <th className="px-4 py-3 font-medium">Run</th>
              <th className="px-4 py-3 font-medium">Template</th>
              <th className="px-4 py-3 font-medium">Status</th>
              <th className="px-4 py-3 font-medium">Updated</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate/10 bg-white">
            {runs.map((run) => (
              <tr key={run.id}>
                <td className="px-4 py-4">
                  <Link className="font-semibold text-pine" to={`/runs/${run.id}`}>
                    {run.id.slice(0, 8)}
                  </Link>
                </td>
                <td className="px-4 py-4">{run.template_id}</td>
                <td className="px-4 py-4"><StatusBadge status={run.status} /></td>
                <td className="px-4 py-4">{new Date(run.updated_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

