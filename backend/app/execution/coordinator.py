from __future__ import annotations

import asyncio

from app.execution.engine import ExecutionEngine


class ExecutionCoordinator:
    def __init__(self, engine: ExecutionEngine) -> None:
        self._engine = engine
        self._tasks: dict[str, asyncio.Task[None]] = {}

    def start(self, run_id: str) -> None:
        existing = self._tasks.get(run_id)
        if existing and not existing.done():
            return
        task = asyncio.create_task(self._engine.execute_run(run_id))
        self._tasks[run_id] = task

        def _cleanup(finished_task: asyncio.Task[None]) -> None:
            current = self._tasks.get(run_id)
            if current is finished_task:
                self._tasks.pop(run_id, None)

        task.add_done_callback(_cleanup)
