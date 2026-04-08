export interface WorkflowTemplateSummary {
  id: string;
  name: string;
  description: string;
  version: string;
  step_count: number;
}

export interface WorkflowStep {
  id: string;
  name: string;
  description: string;
  role: string;
  approval_required: boolean;
}

export interface WorkflowTemplate {
  id: string;
  name: string;
  description: string;
  version: string;
  steps: WorkflowStep[];
}

export interface RunSummary {
  id: string;
  template_id: string;
  status: string;
  current_step_id: string | null;
  created_at: string;
  updated_at: string;
  completed_at: string | null;
}

export interface ApprovalRecord {
  id: string;
  step_id: string;
  status: string;
  reviewer?: string | null;
  notes?: string | null;
  requested_at: string;
  resolved_at?: string | null;
}

export interface StepTrace {
  id: string;
  step_id: string;
  step_name: string;
  role_name: string;
  attempt: number;
  status: string;
  input: Record<string, unknown>;
  output: Record<string, unknown>;
  error_text?: string | null;
  state_before: Record<string, unknown>;
  state_after: Record<string, unknown>;
  duration_ms?: number | null;
  started_at: string;
  completed_at?: string | null;
}

export interface RunDetail {
  run: RunSummary & {
    input: Record<string, unknown>;
    state: Record<string, unknown>;
    memory: Record<string, unknown>;
    error_message?: string | null;
  };
  traces: StepTrace[];
  approval?: ApprovalRecord | null;
}

export interface TraceView extends RunDetail {
  trace_count: number;
  latest_state_delta: Record<string, unknown>;
}

export interface RuntimeSettings {
  app_name: string;
  database_url: string;
  ollama_base_url: string;
  ollama_model: string;
}

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json() as Promise<T>;
}

export const api = {
  listWorkflows: () => request<WorkflowTemplateSummary[]>("/workflows"),
  getWorkflow: (id: string) => request<WorkflowTemplate>(`/workflows/${id}`),
  listRuns: () => request<RunSummary[]>("/runs"),
  getRun: (id: string) => request<RunDetail>(`/runs/${id}`),
  getTrace: (id: string) => request<TraceView>(`/runs/${id}/trace`),
  createRun: (payload: { template_id: string; input: Record<string, unknown> }) =>
    request<RunSummary>("/runs", { method: "POST", body: JSON.stringify(payload) }),
  approveRun: (id: string, payload: { reviewer?: string; notes?: string }) =>
    request<RunSummary>(`/runs/${id}/approve`, { method: "POST", body: JSON.stringify(payload) }),
  rejectRun: (id: string, payload: { reviewer?: string; notes?: string }) =>
    request<RunSummary>(`/runs/${id}/reject`, { method: "POST", body: JSON.stringify(payload) }),
  getSettings: () => request<RuntimeSettings>("/settings"),
  updateSettings: (payload: { ollama_base_url?: string; ollama_model?: string }) =>
    request<RuntimeSettings>("/settings", { method: "PUT", body: JSON.stringify(payload) }),
};

