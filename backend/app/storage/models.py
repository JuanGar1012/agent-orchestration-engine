from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class RunStatus(StrEnum):
    pending = "pending"
    running = "running"
    waiting_approval = "waiting_approval"
    completed = "completed"
    failed = "failed"


class TraceStatus(StrEnum):
    running = "running"
    completed = "completed"
    failed = "failed"
    waiting_approval = "waiting_approval"


class ApprovalStatus(StrEnum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class WorkflowTemplateRecord(BaseModel):
    id: str
    name: str
    description: str
    definition: dict[str, Any]
    is_builtin: bool = True
    created_at: datetime


class RunRecord(BaseModel):
    id: str
    template_id: str
    status: RunStatus
    current_step_id: str | None = None
    input: dict[str, Any] = Field(default_factory=dict)
    state: dict[str, Any] = Field(default_factory=dict)
    memory: dict[str, Any] = Field(default_factory=dict)
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None


class StepTraceRecord(BaseModel):
    id: str
    run_id: str
    step_id: str
    step_name: str
    role_name: str
    attempt: int
    status: TraceStatus
    input: dict[str, Any] = Field(default_factory=dict)
    output: dict[str, Any] = Field(default_factory=dict)
    error_text: str | None = None
    state_before: dict[str, Any] = Field(default_factory=dict)
    state_after: dict[str, Any] = Field(default_factory=dict)
    duration_ms: int | None = None
    started_at: datetime
    completed_at: datetime | None = None


class ApprovalRecord(BaseModel):
    id: str
    run_id: str
    step_id: str
    status: ApprovalStatus
    reviewer: str | None = None
    notes: str | None = None
    requested_at: datetime
    resolved_at: datetime | None = None


class SettingRecord(BaseModel):
    key: str
    value: dict[str, Any]
    updated_at: datetime

