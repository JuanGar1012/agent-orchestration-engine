from __future__ import annotations

import json

from app.agents.base import AgentExecutionRequest, AgentService, AgentStepResult
from app.agents.registry import get_role_definition
from app.services.ollama import OllamaClient


class OllamaAgentService(AgentService):
    def __init__(self, client: OllamaClient) -> None:
        self._client = client

    async def execute(self, request: AgentExecutionRequest) -> AgentStepResult:
        role_definition = get_role_definition(request.role)
        output_contract = {
            "summary": "string",
            "artifact_type": "string",
            "artifact": "object or string",
            "handoff_notes": "string",
            "confidence": "float between 0 and 1",
            "state_patch": "object",
            "citations": ["string"],
        }
        task_payload = {
            "instructions": request.task_prompt,
            "workflow_state": request.workflow_state,
            "workflow_memory": request.workflow_memory,
            "required_json_schema": output_contract,
        }
        raw_result = await self._client.generate_json(
            prompt=json.dumps(task_payload, indent=2),
            system_prompt=f"{role_definition.system_prompt}\n\n{request.system_prompt}",
        )
        result = AgentStepResult.model_validate(raw_result)
        result.raw_response = json.dumps(raw_result)
        return result
