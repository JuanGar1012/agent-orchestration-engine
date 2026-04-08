from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.storage.models import ApprovalRecord, RunRecord, StepTraceRecord
from app.workflows.models import WorkflowTemplate


class RunCreateRequest(BaseModel):
    template_id: str
    input: dict[str, Any] = Field(default_factory=dict)


class ApprovalDecisionRequest(BaseModel):
    reviewer: str | None = None
    notes: str | None = None


class SettingsUpdateRequest(BaseModel):
    ollama_base_url: str | None = None
    ollama_model: str | None = None


class WorkflowTemplateSummary(BaseModel):
    id: str
    name: str
    description: str
    version: str
    step_count: int

    @classmethod
    def from_template(cls, template: WorkflowTemplate) -> "WorkflowTemplateSummary":
        return cls(
            id=template.id,
            name=template.name,
            description=template.description,
            version=template.version,
            step_count=len(template.steps),
        )


class RunSummary(BaseModel):
    id: str
    template_id: str
    status: str
    current_step_id: str | None
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None

    @classmethod
    def from_record(cls, record: RunRecord) -> "RunSummary":
        return cls(
            id=record.id,
            template_id=record.template_id,
            status=record.status,
            current_step_id=record.current_step_id,
            created_at=record.created_at,
            updated_at=record.updated_at,
            completed_at=record.completed_at,
        )


class RunDetail(BaseModel):
    run: RunRecord
    traces: list[StepTraceRecord]
    approval: ApprovalRecord | None = None


class TraceView(BaseModel):
    run: RunRecord
    traces: list[StepTraceRecord]
    approval: ApprovalRecord | None = None
    trace_count: int
    latest_state_delta: dict[str, Any] = Field(default_factory=dict)
