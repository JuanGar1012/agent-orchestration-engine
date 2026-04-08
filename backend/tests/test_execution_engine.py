from __future__ import annotations

from pathlib import Path

from app.agents.base import AgentExecutionRequest, AgentStepResult
from app.core.config import Settings
from app.execution.engine import ExecutionEngine
from app.memory.service import MemoryService
from app.state.service import StateService
from app.storage.database import initialize_database
from app.storage.repositories import ApprovalRepository, RunRepository, StepTraceRepository, WorkflowTemplateRepository
from app.workflows.models import WorkflowStep, WorkflowTemplate, WorkflowTransition
from app.workflows.templates import builtin_template_records


class FakeAgentService:
    def __init__(self, fail_once_on: str | None = None) -> None:
        self.fail_once_on = fail_once_on
        self.failed = False

    async def execute(self, request: AgentExecutionRequest) -> AgentStepResult:
        if self.fail_once_on == request.role and not self.failed:
            self.failed = True
            raise RuntimeError("transient failure")
        return AgentStepResult(
            summary=f"{request.role} completed",
            artifact_type="document",
            artifact={"role": request.role},
            handoff_notes=f"handoff from {request.role}",
            confidence=0.9,
            state_patch={request.role: "done"},
            citations=[],
        )


def make_engine(database_path: Path, agent_service: FakeAgentService) -> ExecutionEngine:
    template_repository = WorkflowTemplateRepository(database_path)
    run_repository = RunRepository(database_path)
    trace_repository = StepTraceRepository(database_path)
    approval_repository = ApprovalRepository(database_path)
    return ExecutionEngine(
        template_repository=template_repository,
        run_repository=run_repository,
        trace_repository=trace_repository,
        approval_repository=approval_repository,
        state_service=StateService(),
        memory_service=MemoryService(),
        agent_service=agent_service,
    )


async def test_builtin_workflow_waits_for_approval_and_completes(tmp_path: Path) -> None:
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'engine.db'}")
    initialize_database(settings)
    template_repository = WorkflowTemplateRepository(settings.database_path)
    for record in builtin_template_records():
        template_repository.upsert_builtin(record)

    state_service = StateService()
    memory_service = MemoryService()
    run_repository = RunRepository(settings.database_path)
    run = run_repository.create(
        template_id="content-brief-pipeline",
        workflow_input={"user_goal": "Ship a launch brief"},
        state=state_service.initialize({"user_goal": "Ship a launch brief"}, {"seed": "value"}),
        memory=memory_service.initialize(),
    )

    engine = make_engine(settings.database_path, FakeAgentService())
    await engine.execute_run(run.id)

    paused = run_repository.get(run.id)
    assert paused is not None
    assert paused.status == "waiting_approval"
    assert paused.current_step_id == "finalizer"

    engine.approve_step(run.id, "finalizer", "tester", "approved")
    await engine.execute_run(run.id)

    completed = run_repository.get(run.id)
    assert completed is not None
    assert completed.status == "completed"
    assert completed.state["final_output"]["artifact"]["role"] == "finalizer"


async def test_step_retries_after_transient_failure(tmp_path: Path) -> None:
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'retry.db'}")
    initialize_database(settings)
    template_repository = WorkflowTemplateRepository(settings.database_path)
    template_repository.upsert_builtin(
        builtin_template_records()[0].model_copy(
            update={
                "id": "retry-template",
                "name": "Retry Template",
                "definition": WorkflowTemplate(
                    id="retry-template",
                    name="Retry Template",
                    description="Single-step retry test",
                    steps=[
                        WorkflowStep(
                            id="writer",
                            name="Write once",
                            description="Tests retry behavior",
                            role="writer",
                            prompt_key="writer",
                            transitions=[WorkflowTransition(next_step_id="")],
                        )
                    ],
                ).model_dump(),
            }
        )
    )

    run_repository = RunRepository(settings.database_path)
    run = run_repository.create(
        template_id="retry-template",
        workflow_input={"user_goal": "Retry"},
        state=StateService().initialize({"user_goal": "Retry"}, {}),
        memory=MemoryService().initialize(),
    )
    trace_repository = StepTraceRepository(settings.database_path)

    engine = make_engine(settings.database_path, FakeAgentService(fail_once_on="writer"))
    await engine.execute_run(run.id)

    refreshed = run_repository.get(run.id)
    traces = trace_repository.list_by_run(run.id)
    assert refreshed is not None
    assert refreshed.status == "completed"
    assert len(traces) == 2
    assert traces[0].status == "failed"
    assert traces[1].status == "completed"
