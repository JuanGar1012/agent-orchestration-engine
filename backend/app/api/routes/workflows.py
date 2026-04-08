from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.api.deps import get_template_repository
from app.execution.schemas import WorkflowTemplateSummary
from app.workflows.models import WorkflowTemplate

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.get("", response_model=list[WorkflowTemplateSummary])
def list_workflows() -> list[WorkflowTemplateSummary]:
    repository = get_template_repository()
    records = repository.list()
    return [
        WorkflowTemplateSummary.from_template(WorkflowTemplate.model_validate(record.definition))
        for record in records
    ]


@router.get("/{template_id}", response_model=WorkflowTemplate)
def get_workflow(template_id: str) -> WorkflowTemplate:
    repository = get_template_repository()
    record = repository.get(template_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Workflow template not found")
    return WorkflowTemplate.model_validate(record.definition)

