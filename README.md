# Agent Orchestration Engine

Local-first multi-agent workflow orchestration built with FastAPI, React, Tailwind, SQLite, Pydantic, and Ollama.

## What it demonstrates

- explicit workflow graph execution
- configurable agent roles and prompts
- shared state and short-term memory
- retry and failure handling
- approval checkpoints
- step-by-step execution tracing
- persisted run history in SQLite
- Docker-ready project structure

## Project structure

```text
backend/
  app/
    agents/
    api/
    core/
    execution/
    memory/
    prompts/
    services/
    state/
    storage/
    workflows/
  tests/
ui/
```

## Backend architecture

- `workflows/` defines explicit workflow templates, steps, transitions, and retry policies.
- `agents/` holds role definitions plus the Ollama-backed agent execution service.
- `execution/` contains the orchestration engine and background run coordinator.
- `state/` manages shared workflow state and state diffing.
- `memory/` stores short-term workflow memory for downstream handoffs.
- `storage/` provides the SQLite schema and repositories for runs, traces, approvals, templates, and settings.
- `api/` exposes workflow, run, trace, approval, and settings routes.

## Workflow model

Each workflow template is an explicit graph of steps:

- `planner`
- `researcher`
- `writer`
- `critic`
- `finalizer`

Each step declares:

- `role`
- `prompt_key`
- `retry` policy
- `transitions`
- `approval_required`

The default templates include:

- `content-brief-pipeline`
- `feature-delivery-pipeline`

## API surface

- `GET /api/workflows`
- `GET /api/workflows/{template_id}`
- `POST /api/runs`
- `GET /api/runs`
- `GET /api/runs/{run_id}`
- `GET /api/runs/{run_id}/trace`
- `POST /api/runs/{run_id}/approve`
- `POST /api/runs/{run_id}/reject`
- `GET /api/settings`
- `PUT /api/settings`

## Local development

1. Copy `.env.example` to `.env`.
2. Start Ollama locally and make sure the configured model is available.
3. Run the backend:

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -e .[dev]
uvicorn app.main:app --reload
```

4. Run the UI:

```bash
cd ui
npm install
npm run dev
```

## Docker

```bash
docker compose up --build
```

The UI is served on `http://localhost:5173` and the backend on `http://localhost:8000`.

## Notes

- Runtime Ollama settings can be edited from the UI and are persisted in SQLite.
- Run history, approvals, traces, and workflow state are stored locally in SQLite.
- The frontend includes pages for templates, new runs, active execution, trace viewing, history, and settings.

## Tests

```bash
cd backend
pytest
```
