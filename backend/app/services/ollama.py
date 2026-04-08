from __future__ import annotations

import json
import re
from typing import Any, Callable

import httpx

from app.core.config import Settings


class OllamaClient:
    def __init__(self, settings: Settings, runtime_resolver: Callable[[], dict[str, str]]) -> None:
        self._settings = settings
        self._runtime_resolver = runtime_resolver

    async def generate_json(self, prompt: str, system_prompt: str, model: str | None = None) -> dict[str, Any]:
        runtime = self._runtime_resolver()
        payload = {
            "model": model or runtime["model"],
            "prompt": prompt,
            "system": system_prompt,
            "stream": False,
            "format": "json",
        }
        async with httpx.AsyncClient(
            base_url=runtime["base_url"],
            timeout=self._settings.request_timeout_seconds,
        ) as client:
            response = await client.post("/api/generate", json=payload)
            response.raise_for_status()
            body = response.json()

        raw_text = body.get("response", "").strip()
        if not raw_text:
            raise ValueError("Ollama returned an empty response")
        return self._coerce_json(raw_text)

    def _coerce_json(self, raw_text: str) -> dict[str, Any]:
        try:
            return json.loads(raw_text)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", raw_text, flags=re.DOTALL)
            if not match:
                raise
            return json.loads(match.group(0))
