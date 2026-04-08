from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.deps import get_settings, get_settings_repository, get_template_repository
from app.api.routes import runs, settings as settings_routes, workflows
from app.storage.database import initialize_database
from app.workflows.templates import builtin_template_records

app = FastAPI(title="Agent Orchestration Engine", version="0.1.0")


@app.on_event("startup")
def on_startup() -> None:
    config = get_settings()
    initialize_database(config)
    template_repository = get_template_repository()
    for record in builtin_template_records():
        template_repository.upsert_builtin(record)
    if get_settings_repository().get("ollama") is None:
        get_settings_repository().set(
            "ollama",
            {"base_url": config.ollama_base_url, "model": config.ollama_model},
        )


app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(workflows.router, prefix=get_settings().api_prefix)
app.include_router(runs.router, prefix=get_settings().api_prefix)
app.include_router(settings_routes.router, prefix=get_settings().api_prefix)


@app.get("/healthz")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
