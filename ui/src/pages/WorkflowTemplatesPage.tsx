import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { api, type WorkflowTemplateSummary } from "../api/client";

export function WorkflowTemplatesPage() {
  const [templates, setTemplates] = useState<WorkflowTemplateSummary[]>([]);

  useEffect(() => {
    api.listWorkflows().then(setTemplates).catch(console.error);
  }, []);

  return (
    <div className="grid gap-5 lg:grid-cols-2">
      {templates.map((template) => (
        <article key={template.id} className="rounded-panel border border-white/70 bg-white/85 p-6 shadow-panel">
          <p className="text-xs uppercase tracking-[0.3em] text-pine/70">Workflow template</p>
          <h2 className="mt-3 text-2xl font-semibold">{template.name}</h2>
          <p className="mt-3 text-sm text-slate">{template.description}</p>
          <div className="mt-5 flex flex-wrap gap-2">
            <span className="rounded-full bg-mist px-3 py-1 text-xs uppercase tracking-[0.2em] text-slate">
              Version {template.version}
            </span>
            <span className="rounded-full bg-sand px-3 py-1 text-xs uppercase tracking-[0.2em] text-ink">
              {template.step_count} steps
            </span>
          </div>
          <Link
            to={`/runs/new?template=${template.id}`}
            className="mt-6 inline-flex rounded-full bg-ink px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate"
          >
            Launch workflow
          </Link>
        </article>
      ))}
    </div>
  );
}

