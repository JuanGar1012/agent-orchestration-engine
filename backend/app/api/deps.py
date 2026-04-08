from __future__ import annotations

from functools import lru_cache

from app.agents.service import OllamaAgentService
from app.core.config import Settings, settings
from app.execution.coordinator import ExecutionCoordinator
from app.execution.engine import ExecutionEngine
from app.memory.service import MemoryService
from app.services.ollama import OllamaClient
from app.state.service import StateService
from app.storage.repositories import (
    ApprovalRepository,
    RunRepository,
    SettingsRepository,
    StepTraceRepository,
    WorkflowTemplateRepository,
)


@lru_cache
def get_settings() -> Settings:
    return settings


@lru_cache
def get_template_repository() -> WorkflowTemplateRepository:
    return WorkflowTemplateRepository(get_settings().database_path)


@lru_cache
def get_run_repository() -> RunRepository:
    return RunRepository(get_settings().database_path)


@lru_cache
def get_trace_repository() -> StepTraceRepository:
    return StepTraceRepository(get_settings().database_path)


@lru_cache
def get_approval_repository() -> ApprovalRepository:
    return ApprovalRepository(get_settings().database_path)


@lru_cache
def get_settings_repository() -> SettingsRepository:
    return SettingsRepository(get_settings().database_path)


@lru_cache
def get_state_service() -> StateService:
    return StateService()


@lru_cache
def get_memory_service() -> MemoryService:
    return MemoryService()


def get_runtime_ollama_settings() -> dict[str, str]:
    config = get_settings()
    record = get_settings_repository().get("ollama")
    if record is None:
        return {"base_url": config.ollama_base_url, "model": config.ollama_model}
    return {
        "base_url": record.value.get("base_url", config.ollama_base_url),
        "model": record.value.get("model", config.ollama_model),
    }


@lru_cache
def get_agent_service() -> OllamaAgentService:
    return OllamaAgentService(OllamaClient(get_settings(), get_runtime_ollama_settings))


@lru_cache
def get_execution_engine() -> ExecutionEngine:
    return ExecutionEngine(
        template_repository=get_template_repository(),
        run_repository=get_run_repository(),
        trace_repository=get_trace_repository(),
        approval_repository=get_approval_repository(),
        state_service=get_state_service(),
        memory_service=get_memory_service(),
        agent_service=get_agent_service(),
    )


@lru_cache
def get_execution_coordinator() -> ExecutionCoordinator:
    return ExecutionCoordinator(get_execution_engine())
