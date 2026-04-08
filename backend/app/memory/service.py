from __future__ import annotations

from copy import deepcopy
from datetime import UTC, datetime

from app.agents.base import AgentStepResult
from app.workflows.models import WorkflowStep


class MemoryService:
    def initialize(self) -> dict:
        return {"recent_events": [], "agent_handoffs": []}

    def record_step(self, memory: dict, step: WorkflowStep, result: AgentStepResult) -> dict:
        next_memory = deepcopy(memory)
        next_memory.setdefault("recent_events", [])
        next_memory.setdefault("agent_handoffs", [])
        next_memory["recent_events"].append(
            {
                "timestamp": datetime.now(UTC).isoformat(),
                "step_id": step.id,
                "role": step.role,
                "summary": result.summary,
            }
        )
        next_memory["recent_events"] = next_memory["recent_events"][-10:]
        next_memory["agent_handoffs"].append({"from_role": step.role, "notes": result.handoff_notes})
        next_memory["agent_handoffs"] = next_memory["agent_handoffs"][-10:]
        return next_memory
