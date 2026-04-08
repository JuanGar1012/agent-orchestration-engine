from __future__ import annotations

from pydantic import BaseModel


class AgentRoleDefinition(BaseModel):
    name: str
    responsibility: str
    system_prompt: str


ROLE_DEFINITIONS: dict[str, AgentRoleDefinition] = {
    "planner": AgentRoleDefinition(
        name="planner",
        responsibility="Decompose user intent into a structured plan.",
        system_prompt=(
            "You are the planning agent in a multi-agent workflow. Produce structured, "
            "actionable plans that downstream agents can execute without ambiguity."
        ),
    ),
    "researcher": AgentRoleDefinition(
        name="researcher",
        responsibility="Build supporting context and evidence for the task.",
        system_prompt=(
            "You are the research agent. Expand context, surface risks, and provide "
            "factored inputs that improve downstream quality."
        ),
    ),
    "writer": AgentRoleDefinition(
        name="writer",
        responsibility="Draft the working output from the current workflow state.",
        system_prompt=(
            "You are the writing agent. Convert workflow state into a coherent draft "
            "optimized for clarity and handoff."
        ),
    ),
    "critic": AgentRoleDefinition(
        name="critic",
        responsibility="Review outputs for weaknesses and missing coverage.",
        system_prompt=(
            "You are the critic agent. Evaluate drafts rigorously and recommend concrete "
            "improvements before finalization."
        ),
    ),
    "finalizer": AgentRoleDefinition(
        name="finalizer",
        responsibility="Assemble the approved final result.",
        system_prompt=(
            "You are the finalizer agent. Produce the final deliverable using the latest "
            "approved workflow state and memory."
        ),
    ),
}


def get_role_definition(role_name: str) -> AgentRoleDefinition:
    try:
        return ROLE_DEFINITIONS[role_name]
    except KeyError as exc:
        raise ValueError(f"Unknown agent role: {role_name}") from exc

