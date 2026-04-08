from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import get_runtime_ollama_settings, get_settings, get_settings_repository
from app.execution.schemas import SettingsUpdateRequest

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("")
def get_runtime_settings() -> dict:
    config = get_settings()
    runtime = get_runtime_ollama_settings()
    return {
        "app_name": config.app_name,
        "database_url": config.database_url,
        "ollama_base_url": runtime["base_url"],
        "ollama_model": runtime["model"],
    }


@router.put("")
def update_runtime_settings(payload: SettingsUpdateRequest) -> dict:
    config = get_settings()
    current = {
        "base_url": payload.ollama_base_url or config.ollama_base_url,
        "model": payload.ollama_model or config.ollama_model,
    }
    get_settings_repository().set("ollama", current)
    return current
