from __future__ import annotations

PROMPTS: dict[str, str] = {
    "planner": (
        "Break the user goal into executable work packages. Produce a concise plan, "
        "assumptions, and handoff guidance for downstream agents."
    ),
    "researcher": (
        "Expand the plan with factual context, implementation constraints, technical "
        "risks, and recommended inputs for the writer."
    ),
    "writer": (
        "Convert the available plan and research into a polished deliverable. Optimize "
        "for clarity, structure, and execution readiness."
    ),
    "critic": (
        "Review the current draft critically. Identify weak claims, missing evidence, "
        "logic gaps, and concrete changes required before finalization."
    ),
    "finalizer": (
        "Produce the final output by incorporating the latest approved state, critique, "
        "and workflow memory. Keep the result directly usable."
    ),
}


def get_prompt(prompt_key: str) -> str:
    try:
        return PROMPTS[prompt_key]
    except KeyError as exc:
        raise ValueError(f"Unknown prompt key: {prompt_key}") from exc
