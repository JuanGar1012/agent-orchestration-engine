from __future__ import annotations

from copy import deepcopy

from app.agents.base import AgentStepResult
from app.state.models import WorkflowState
from app.workflows.models import WorkflowStep


class StateService:
    def initialize(self, workflow_input: dict, initial_state: dict) -> dict:
        base_state = WorkflowState(input=workflow_input).model_dump()
        base_state["metadata"].update(initial_state)
        return base_state

    def apply_step_result(self, current_state: dict, step: WorkflowStep, result: AgentStepResult) -> dict:
        next_state = deepcopy(current_state)
        next_state.setdefault("artifacts", {})
        next_state.setdefault("metadata", {})
        next_state.setdefault("checkpoints", {})
        next_state.setdefault("final_output", {})

        next_state["artifacts"][step.id] = {
            "step_name": step.name,
            "summary": result.summary,
            "artifact_type": result.artifact_type,
            "artifact": result.artifact,
            "handoff_notes": result.handoff_notes,
            "citations": result.citations,
        }
        next_state["metadata"]["last_completed_step"] = step.id
        next_state["metadata"]["last_role"] = step.role
        next_state["metadata"]["last_confidence"] = result.confidence
        for key, value in result.state_patch.items():
            next_state["checkpoints"][key] = value
        if step.role == "finalizer":
            next_state["final_output"] = {
                "summary": result.summary,
                "artifact": result.artifact,
                "citations": result.citations,
            }
        return next_state

    def diff(self, before: dict, after: dict) -> dict:
        delta: dict = {}
        for key in sorted(set(before) | set(after)):
            if before.get(key) != after.get(key):
                delta[key] = {"before": before.get(key), "after": after.get(key)}
        return delta

