from __future__ import annotations

from typing import Any, Protocol

from pydantic import BaseModel, Field


class AgentExecutionRequest(BaseModel):
    role: str
    system_prompt: str
    task_prompt: str
    workflow_state: dict[str, Any] = Field(default_factory=dict)
    workflow_memory: dict[str, Any] = Field(default_factory=dict)


class AgentStepResult(BaseModel):
    summary: str
    artifact_type: str = "note"
    artifact: Any = None
    handoff_notes: str = ""
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    state_patch: dict[str, Any] = Field(default_factory=dict)
    citations: list[str] = Field(default_factory=list)
    raw_response: str = ""


class AgentService(Protocol):
    async def execute(self, request: AgentExecutionRequest) -> AgentStepResult:
        ...

