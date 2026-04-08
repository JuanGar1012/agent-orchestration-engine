import { FormEvent, useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";

import { api, type WorkflowTemplateSummary } from "../api/client";

export function NewRunPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [templates, setTemplates] = useState<WorkflowTemplateSummary[]>([]);
  const [templateId, setTemplateId] = useState(searchParams.get("template") ?? "");
  const [goal, setGoal] = useState("");
  const [context, setContext] = useState('{\n  "user_goal": "",\n  "constraints": []\n}');

  useEffect(() => {
    api.listWorkflows().then((items) => {
      setTemplates(items);
      if (!templateId && items[0]) {
        setTemplateId(items[0].id);
      }
    }).catch(console.error);
  }, [templateId]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const parsed = JSON.parse(context) as Record<string, unknown>;
    parsed.user_goal = goal;
    const run = await api.createRun({ template_id: templateId, input: parsed });
    navigate(`/runs/${run.id}`);
  }

  return (
    <form onSubmit={handleSubmit} className="grid gap-5 lg:grid-cols-[1fr_1.3fr]">
      <section className="rounded-panel border border-white/70 bg-white/85 p-6 shadow-panel">
        <p className="text-xs uppercase tracking-[0.3em] text-pine/70">New run</p>
        <h2 className="mt-3 text-2xl font-semibold">Launch a workflow</h2>
        <label className="mt-6 block text-sm font-medium text-slate">
          Workflow template
          <select
            className="mt-2 w-full rounded-2xl border border-slate/10 bg-mist px-4 py-3 outline-none"
            value={templateId}
            onChange={(event) => setTemplateId(event.target.value)}
          >
            {templates.map((template) => (
              <option key={template.id} value={template.id}>
                {template.name}
              </option>
            ))}
          </select>
        </label>
        <label className="mt-5 block text-sm font-medium text-slate">
          Goal
          <textarea
            className="mt-2 min-h-32 w-full rounded-2xl border border-slate/10 bg-mist px-4 py-3 outline-none"
            value={goal}
            onChange={(event) => setGoal(event.target.value)}
            placeholder="Describe the workflow objective."
          />
        </label>
        <button className="mt-6 rounded-full bg-ember px-5 py-3 text-sm font-semibold text-white transition hover:brightness-95">
          Start run
        </button>
      </section>
      <section className="rounded-panel border border-white/70 bg-white/85 p-6 shadow-panel">
        <p className="text-xs uppercase tracking-[0.3em] text-pine/70">Structured input</p>
        <h2 className="mt-3 text-2xl font-semibold">Initial workflow context</h2>
        <textarea
          className="mt-6 min-h-[24rem] w-full rounded-2xl border border-slate/10 bg-[#f6f7f2] px-4 py-3 font-mono text-sm outline-none"
          value={context}
          onChange={(event) => setContext(event.target.value)}
        />
      </section>
    </form>
  );
}

