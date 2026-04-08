from __future__ import annotations

import asyncio
from copy import deepcopy
from datetime import UTC, datetime
from time import perf_counter
from uuid import uuid4

from app.agents.base import AgentExecutionRequest, AgentService
from app.memory.service import MemoryService
from app.prompts.registry import get_prompt
from app.state.service import StateService
from app.storage.models import ApprovalStatus, RunStatus, StepTraceRecord, TraceStatus
from app.storage.repositories import ApprovalRepository, RunRepository, StepTraceRepository, WorkflowTemplateRepository
from app.workflows.models import WorkflowStep, WorkflowTemplate


class ExecutionEngine:
    def __init__(
        self,
        template_repository: WorkflowTemplateRepository,
        run_repository: RunRepository,
        trace_repository: StepTraceRepository,
        approval_repository: ApprovalRepository,
        state_service: StateService,
        memory_service: MemoryService,
        agent_service: AgentService,
    ) -> None:
        self._template_repository = template_repository
        self._run_repository = run_repository
        self._trace_repository = trace_repository
        self._approval_repository = approval_repository
        self._state_service = state_service
        self._memory_service = memory_service
        self._agent_service = agent_service

    async def execute_run(self, run_id: str) -> None:
        run = self._require_run(run_id)
        template = self._load_template(run.template_id)
        step_map = template.step_map()

        if run.started_at is None:
            run.started_at = datetime.now(UTC)
        run.status = RunStatus.running
        self._run_repository.update(run)

        next_step_id = run.current_step_id or template.first_step_id
        while next_step_id:
            step = step_map[next_step_id]
            if step.approval_required:
                pending_approval = self._approval_repository.get_pending_for_step(run.id, step.id)
                if pending_approval is not None:
                    run.status = RunStatus.waiting_approval
                    run.current_step_id = step.id
                    self._run_repository.update(run)
                    return

            success = await self._execute_step(run_id=run.id, step=step, template=template)
            run = self._require_run(run_id)
            if not success:
                run.status = RunStatus.failed
                run.completed_at = datetime.now(UTC)
                self._run_repository.update(run)
                return

            next_step_id = self._resolve_next_step(step)
            if next_step_id and step_map[next_step_id].approval_required:
                if self._approval_repository.get_pending_for_step(run.id, next_step_id) is None:
                    self._approval_repository.create_pending(run.id, next_step_id)
                run.status = RunStatus.waiting_approval
                run.current_step_id = next_step_id
                self._run_repository.update(run)
                return

            run.current_step_id = next_step_id
            run.status = RunStatus.running if next_step_id else RunStatus.completed
            if next_step_id is None:
                run.completed_at = datetime.now(UTC)
            self._run_repository.update(run)

        run.status = RunStatus.completed
        run.completed_at = datetime.now(UTC)
        self._run_repository.update(run)

    async def _execute_step(self, run_id: str, step: WorkflowStep, template: WorkflowTemplate) -> bool:
        run = self._require_run(run_id)
        state_before = deepcopy(run.state)

        for attempt in range(1, step.retry.max_attempts + 1):
            trace = StepTraceRecord(
                id=str(uuid4()),
                run_id=run.id,
                step_id=step.id,
                step_name=step.name,
                role_name=step.role,
                attempt=attempt,
                status=TraceStatus.running,
                input=self._build_step_input(run.state, run.memory, step, template),
                output={},
                state_before=state_before,
                state_after=state_before,
                started_at=datetime.now(UTC),
            )
            self._trace_repository.create(trace)

            started = perf_counter()
            try:
                request = AgentExecutionRequest(
                    role=step.role,
                    system_prompt=get_prompt(step.prompt_key),
                    task_prompt=self._format_task_prompt(step, trace.input),
                    workflow_state=run.state,
                    workflow_memory=run.memory,
                )
                result = await self._agent_service.execute(request)
                updated_state = self._state_service.apply_step_result(run.state, step, result)
                updated_memory = self._memory_service.record_step(run.memory, step, result)

                run.state = updated_state
                run.memory = updated_memory
                run.error_message = None
                self._run_repository.update(run)

                trace.status = TraceStatus.completed
                trace.output = result.model_dump()
                trace.state_after = updated_state
                trace.duration_ms = int((perf_counter() - started) * 1000)
                trace.completed_at = datetime.now(UTC)
                self._trace_repository.update(trace)
                return True
            except Exception as exc:  # noqa: BLE001
                trace.status = TraceStatus.failed
                trace.error_text = str(exc)
                trace.duration_ms = int((perf_counter() - started) * 1000)
                trace.completed_at = datetime.now(UTC)
                self._trace_repository.update(trace)

                run.error_message = str(exc)
                self._run_repository.update(run)
                if attempt >= step.retry.max_attempts:
                    return False
                await asyncio.sleep(step.retry.backoff_seconds)
        return False

    def _build_step_input(self, state: dict, memory: dict, step: WorkflowStep, template: WorkflowTemplate) -> dict:
        return {
            "workflow_id": template.id,
            "workflow_name": template.name,
            "step": {
                "id": step.id,
                "name": step.name,
                "description": step.description,
                "role": step.role,
            },
            "state": state,
            "memory": memory,
        }

    def _format_task_prompt(self, step: WorkflowStep, payload: dict) -> str:
        return (
            f"Execute workflow step `{step.id}`.\n"
            f"Description: {step.description}\n"
            f"Input payload:\n{payload}"
        )

    def _resolve_next_step(self, step: WorkflowStep) -> str | None:
        for transition in step.transitions:
            if transition.condition == "success":
                return transition.next_step_id
        return None

    def _load_template(self, template_id: str) -> WorkflowTemplate:
        record = self._template_repository.get(template_id)
        if record is None:
            raise ValueError(f"Workflow template `{template_id}` was not found")
        return WorkflowTemplate.model_validate(record.definition)

    def _require_run(self, run_id: str):
        run = self._run_repository.get(run_id)
        if run is None:
            raise ValueError(f"Run `{run_id}` was not found")
        return run

    def approve_step(self, run_id: str, step_id: str, reviewer: str | None, notes: str | None) -> None:
        self._approval_repository.resolve(run_id, step_id, ApprovalStatus.approved, reviewer, notes)

    def reject_step(self, run_id: str, step_id: str, reviewer: str | None, notes: str | None) -> None:
        self._approval_repository.resolve(run_id, step_id, ApprovalStatus.rejected, reviewer, notes)
        run = self._require_run(run_id)
        run.status = RunStatus.failed
        run.error_message = f"Approval rejected for step `{step_id}`"
        run.completed_at = datetime.now(UTC)
        self._run_repository.update(run)
