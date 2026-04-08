from __future__ import annotations

from datetime import UTC, datetime

from app.storage.models import WorkflowTemplateRecord
from app.workflows.models import RetryPolicy, WorkflowStep, WorkflowTemplate, WorkflowTransition


def builtin_templates() -> list[WorkflowTemplate]:
    return [
        WorkflowTemplate(
            id="content-brief-pipeline",
            name="Content Brief Pipeline",
            description="Planner -> Researcher -> Writer -> Critic -> Finalizer with approval before finalization.",
            initial_state={"project_type": "content-brief"},
            steps=[
                WorkflowStep(
                    id="planner",
                    name="Plan work",
                    description="Decompose the incoming objective into an actionable plan.",
                    role="planner",
                    prompt_key="planner",
                    retry=RetryPolicy(max_attempts=2, backoff_seconds=1),
                    transitions=[WorkflowTransition(next_step_id="researcher")],
                ),
                WorkflowStep(
                    id="researcher",
                    name="Research context",
                    description="Expand context and gather technical constraints.",
                    role="researcher",
                    prompt_key="researcher",
                    retry=RetryPolicy(max_attempts=2, backoff_seconds=1),
                    transitions=[WorkflowTransition(next_step_id="writer")],
                ),
                WorkflowStep(
                    id="writer",
                    name="Draft deliverable",
                    description="Create the initial deliverable draft.",
                    role="writer",
                    prompt_key="writer",
                    retry=RetryPolicy(max_attempts=2, backoff_seconds=1),
                    transitions=[WorkflowTransition(next_step_id="critic")],
                ),
                WorkflowStep(
                    id="critic",
                    name="Critique draft",
                    description="Review the draft and recommend changes.",
                    role="critic",
                    prompt_key="critic",
                    retry=RetryPolicy(max_attempts=2, backoff_seconds=1),
                    transitions=[WorkflowTransition(next_step_id="finalizer")],
                ),
                WorkflowStep(
                    id="finalizer",
                    name="Finalize output",
                    description="Produce the final approved output.",
                    role="finalizer",
                    prompt_key="finalizer",
                    approval_required=True,
                    retry=RetryPolicy(max_attempts=1, backoff_seconds=0),
                    transitions=[],
                ),
            ],
        ),
        WorkflowTemplate(
            id="feature-delivery-pipeline",
            name="Feature Delivery Pipeline",
            description="Architectural workflow for product feature specification and review.",
            initial_state={"project_type": "feature-delivery"},
            steps=[
                WorkflowStep(
                    id="planner",
                    name="Plan feature",
                    description="Turn the requested feature into a staged execution plan.",
                    role="planner",
                    prompt_key="planner",
                    transitions=[WorkflowTransition(next_step_id="researcher")],
                ),
                WorkflowStep(
                    id="researcher",
                    name="Investigate constraints",
                    description="Assess integration concerns, dependencies, and risks.",
                    role="researcher",
                    prompt_key="researcher",
                    transitions=[WorkflowTransition(next_step_id="writer")],
                ),
                WorkflowStep(
                    id="writer",
                    name="Write spec",
                    description="Draft a technical implementation specification.",
                    role="writer",
                    prompt_key="writer",
                    transitions=[WorkflowTransition(next_step_id="critic")],
                ),
                WorkflowStep(
                    id="critic",
                    name="Review spec",
                    description="Pressure-test the spec for completeness and quality.",
                    role="critic",
                    prompt_key="critic",
                    approval_required=True,
                    transitions=[WorkflowTransition(next_step_id="finalizer")],
                ),
                WorkflowStep(
                    id="finalizer",
                    name="Publish final packet",
                    description="Create the final approved specification package.",
                    role="finalizer",
                    prompt_key="finalizer",
                ),
            ],
        ),
    ]


def builtin_template_records() -> list[WorkflowTemplateRecord]:
    now = datetime.now(UTC)
    return [
        WorkflowTemplateRecord(
            id=template.id,
            name=template.name,
            description=template.description,
            definition=template.model_dump(),
            is_builtin=True,
            created_at=now,
        )
        for template in builtin_templates()
    ]

