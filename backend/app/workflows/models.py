from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class StepType(StrEnum):
    agent = "agent"
    checkpoint = "checkpoint"


class RetryPolicy(BaseModel):
    max_attempts: int = Field(default=2, ge=1, le=10)
    backoff_seconds: float = Field(default=1.0, ge=0.0, le=60.0)


class WorkflowTransition(BaseModel):
    next_step_id: str
    condition: str = "success"


class WorkflowStep(BaseModel):
    id: str
    name: str
    description: str
    type: StepType = StepType.agent
    role: str
    prompt_key: str
    approval_required: bool = False
    retry: RetryPolicy = Field(default_factory=RetryPolicy)
    transitions: list[WorkflowTransition] = Field(default_factory=list)
    input_bindings: dict[str, str] = Field(default_factory=dict)


class WorkflowTemplate(BaseModel):
    id: str
    name: str
    description: str
    version: str = "1.0.0"
    initial_state: dict[str, Any] = Field(default_factory=dict)
    steps: list[WorkflowStep]

    @property
    def first_step_id(self) -> str:
        return self.steps[0].id

    def step_map(self) -> dict[str, WorkflowStep]:
        return {step.id: step for step in self.steps}

