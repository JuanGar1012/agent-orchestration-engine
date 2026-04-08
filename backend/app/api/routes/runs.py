from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.api.deps import (
    get_approval_repository,
    get_execution_coordinator,
    get_execution_engine,
    get_memory_service,
    get_run_repository,
    get_state_service,
    get_template_repository,
    get_trace_repository,
)
from app.execution.schemas import ApprovalDecisionRequest, RunCreateRequest, RunDetail, RunSummary, TraceView
from app.state.models import WorkflowState
from app.workflows.models import WorkflowTemplate

router = APIRouter(prefix="/runs", tags=["runs"])


@router.get("", response_model=list[RunSummary])
def list_runs() -> list[RunSummary]:
    repository = get_run_repository()
    return [RunSummary.from_record(run) for run in repository.list()]


@router.post("", response_model=RunSummary, status_code=status.HTTP_201_CREATED)
def create_run(payload: RunCreateRequest) -> RunSummary:
    template_record = get_template_repository().get(payload.template_id)
    if template_record is None:
        raise HTTPException(status_code=404, detail="Workflow template not found")

    template = WorkflowTemplate.model_validate(template_record.definition)
    state = get_state_service().initialize(payload.input, template.initial_state)
    memory = get_memory_service().initialize()
    run = get_run_repository().create(
        template_id=payload.template_id,
        workflow_input=payload.input,
        state=WorkflowState.model_validate(state).model_dump(),
        memory=memory,
    )
    get_execution_coordinator().start(run.id)
    return RunSummary.from_record(run)


@router.get("/{run_id}", response_model=RunDetail)
def get_run(run_id: str) -> RunDetail:
    repository = get_run_repository()
    run = repository.get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return RunDetail(
        run=run,
        traces=get_trace_repository().list_by_run(run_id),
        approval=get_approval_repository().latest_by_run(run_id),
    )


@router.get("/{run_id}/trace", response_model=TraceView)
def get_trace(run_id: str) -> TraceView:
    run = get_run_repository().get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    traces = get_trace_repository().list_by_run(run_id)
    latest_delta = {}
    if traces:
        latest = traces[-1]
        latest_delta = get_state_service().diff(latest.state_before, latest.state_after)
    return TraceView(
        run=run,
        traces=traces,
        approval=get_approval_repository().latest_by_run(run_id),
        trace_count=len(traces),
        latest_state_delta=latest_delta,
    )


@router.post("/{run_id}/approve", response_model=RunSummary)
def approve_run_step(run_id: str, payload: ApprovalDecisionRequest) -> RunSummary:
    run = get_run_repository().get(run_id)
    if run is None or run.current_step_id is None:
        raise HTTPException(status_code=404, detail="Run or pending step not found")
    get_execution_engine().approve_step(run_id, run.current_step_id, payload.reviewer, payload.notes)
    get_execution_coordinator().start(run_id)
    refreshed = get_run_repository().get(run_id)
    if refreshed is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return RunSummary.from_record(refreshed)


@router.post("/{run_id}/reject", response_model=RunSummary)
def reject_run_step(run_id: str, payload: ApprovalDecisionRequest) -> RunSummary:
    run = get_run_repository().get(run_id)
    if run is None or run.current_step_id is None:
        raise HTTPException(status_code=404, detail="Run or pending step not found")
    get_execution_engine().reject_step(run_id, run.current_step_id, payload.reviewer, payload.notes)
    refreshed = get_run_repository().get(run_id)
    if refreshed is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return RunSummary.from_record(refreshed)

