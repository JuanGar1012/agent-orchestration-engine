from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.storage.database import connect
from app.storage.models import (
    ApprovalRecord,
    ApprovalStatus,
    RunRecord,
    RunStatus,
    SettingRecord,
    StepTraceRecord,
    TraceStatus,
    WorkflowTemplateRecord,
)


def _now() -> datetime:
    return datetime.now(UTC)


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def _parse_datetime(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


class WorkflowTemplateRepository:
    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path

    def upsert_builtin(self, record: WorkflowTemplateRecord) -> None:
        with connect(self._database_path) as connection:
            connection.execute(
                """
                INSERT INTO workflow_templates (id, name, description, definition_json, is_builtin, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                  name = excluded.name,
                  description = excluded.description,
                  definition_json = excluded.definition_json,
                  is_builtin = excluded.is_builtin
                """,
                (
                    record.id,
                    record.name,
                    record.description,
                    json.dumps(record.definition),
                    int(record.is_builtin),
                    _iso(record.created_at),
                ),
            )
            connection.commit()

    def list(self) -> list[WorkflowTemplateRecord]:
        with connect(self._database_path) as connection:
            rows = connection.execute("SELECT * FROM workflow_templates ORDER BY name").fetchall()
        return [self._hydrate_template(row) for row in rows]

    def get(self, template_id: str) -> WorkflowTemplateRecord | None:
        with connect(self._database_path) as connection:
            row = connection.execute(
                "SELECT * FROM workflow_templates WHERE id = ?",
                (template_id,),
            ).fetchone()
        return self._hydrate_template(row) if row else None

    def _hydrate_template(self, row: Any) -> WorkflowTemplateRecord:
        return WorkflowTemplateRecord(
            id=row["id"],
            name=row["name"],
            description=row["description"],
            definition=json.loads(row["definition_json"]),
            is_builtin=bool(row["is_builtin"]),
            created_at=datetime.fromisoformat(row["created_at"]),
        )


class RunRepository:
    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path

    def create(self, template_id: str, workflow_input: dict, state: dict, memory: dict) -> RunRecord:
        now = _now()
        run = RunRecord(
            id=str(uuid4()),
            template_id=template_id,
            status=RunStatus.pending,
            input=workflow_input,
            state=state,
            memory=memory,
            created_at=now,
            updated_at=now,
        )
        with connect(self._database_path) as connection:
            connection.execute(
                """
                INSERT INTO runs (
                  id, template_id, status, current_step_id, input_json, state_json, memory_json,
                  error_message, created_at, updated_at, started_at, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run.id,
                    run.template_id,
                    run.status,
                    run.current_step_id,
                    json.dumps(run.input),
                    json.dumps(run.state),
                    json.dumps(run.memory),
                    run.error_message,
                    _iso(run.created_at),
                    _iso(run.updated_at),
                    _iso(run.started_at),
                    _iso(run.completed_at),
                ),
            )
            connection.commit()
        return run

    def get(self, run_id: str) -> RunRecord | None:
        with connect(self._database_path) as connection:
            row = connection.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        return self._hydrate_run(row) if row else None

    def list(self, limit: int = 50) -> list[RunRecord]:
        with connect(self._database_path) as connection:
            rows = connection.execute(
                "SELECT * FROM runs ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [self._hydrate_run(row) for row in rows]

    def update(self, run: RunRecord) -> RunRecord:
        run.updated_at = _now()
        with connect(self._database_path) as connection:
            connection.execute(
                """
                UPDATE runs
                SET status = ?, current_step_id = ?, input_json = ?, state_json = ?, memory_json = ?,
                    error_message = ?, updated_at = ?, started_at = ?, completed_at = ?
                WHERE id = ?
                """,
                (
                    run.status,
                    run.current_step_id,
                    json.dumps(run.input),
                    json.dumps(run.state),
                    json.dumps(run.memory),
                    run.error_message,
                    _iso(run.updated_at),
                    _iso(run.started_at),
                    _iso(run.completed_at),
                    run.id,
                ),
            )
            connection.commit()
        return run

    def _hydrate_run(self, row: Any) -> RunRecord:
        return RunRecord(
            id=row["id"],
            template_id=row["template_id"],
            status=RunStatus(row["status"]),
            current_step_id=row["current_step_id"],
            input=json.loads(row["input_json"]),
            state=json.loads(row["state_json"]),
            memory=json.loads(row["memory_json"]),
            error_message=row["error_message"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
            started_at=_parse_datetime(row["started_at"]),
            completed_at=_parse_datetime(row["completed_at"]),
        )


class StepTraceRepository:
    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path

    def create(self, trace: StepTraceRecord) -> StepTraceRecord:
        with connect(self._database_path) as connection:
            connection.execute(
                """
                INSERT INTO step_traces (
                  id, run_id, step_id, step_name, role_name, attempt, status, input_json, output_json,
                  error_text, state_before_json, state_after_json, duration_ms, started_at, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    trace.id,
                    trace.run_id,
                    trace.step_id,
                    trace.step_name,
                    trace.role_name,
                    trace.attempt,
                    trace.status,
                    json.dumps(trace.input),
                    json.dumps(trace.output),
                    trace.error_text,
                    json.dumps(trace.state_before),
                    json.dumps(trace.state_after),
                    trace.duration_ms,
                    _iso(trace.started_at),
                    _iso(trace.completed_at),
                ),
            )
            connection.commit()
        return trace

    def update(self, trace: StepTraceRecord) -> StepTraceRecord:
        with connect(self._database_path) as connection:
            connection.execute(
                """
                UPDATE step_traces
                SET status = ?, input_json = ?, output_json = ?, error_text = ?, state_before_json = ?,
                    state_after_json = ?, duration_ms = ?, completed_at = ?
                WHERE id = ?
                """,
                (
                    trace.status,
                    json.dumps(trace.input),
                    json.dumps(trace.output),
                    trace.error_text,
                    json.dumps(trace.state_before),
                    json.dumps(trace.state_after),
                    trace.duration_ms,
                    _iso(trace.completed_at),
                    trace.id,
                ),
            )
            connection.commit()
        return trace

    def list_by_run(self, run_id: str) -> list[StepTraceRecord]:
        with connect(self._database_path) as connection:
            rows = connection.execute(
                "SELECT * FROM step_traces WHERE run_id = ? ORDER BY started_at, attempt",
                (run_id,),
            ).fetchall()
        return [self._hydrate_trace(row) for row in rows]

    def _hydrate_trace(self, row: Any) -> StepTraceRecord:
        return StepTraceRecord(
            id=row["id"],
            run_id=row["run_id"],
            step_id=row["step_id"],
            step_name=row["step_name"],
            role_name=row["role_name"],
            attempt=row["attempt"],
            status=TraceStatus(row["status"]),
            input=json.loads(row["input_json"]),
            output=json.loads(row["output_json"]),
            error_text=row["error_text"],
            state_before=json.loads(row["state_before_json"]),
            state_after=json.loads(row["state_after_json"]),
            duration_ms=row["duration_ms"],
            started_at=datetime.fromisoformat(row["started_at"]),
            completed_at=_parse_datetime(row["completed_at"]),
        )


class ApprovalRepository:
    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path

    def get_pending_for_step(self, run_id: str, step_id: str) -> ApprovalRecord | None:
        with connect(self._database_path) as connection:
            row = connection.execute(
                """
                SELECT * FROM approvals
                WHERE run_id = ? AND step_id = ? AND status = ?
                ORDER BY requested_at DESC
                LIMIT 1
                """,
                (run_id, step_id, ApprovalStatus.pending),
            ).fetchone()
        return self._hydrate_approval(row) if row else None

    def create_pending(self, run_id: str, step_id: str) -> ApprovalRecord:
        approval = ApprovalRecord(
            id=str(uuid4()),
            run_id=run_id,
            step_id=step_id,
            status=ApprovalStatus.pending,
            requested_at=_now(),
        )
        with connect(self._database_path) as connection:
            connection.execute(
                """
                INSERT INTO approvals (id, run_id, step_id, status, reviewer, notes, requested_at, resolved_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    approval.id,
                    approval.run_id,
                    approval.step_id,
                    approval.status,
                    approval.reviewer,
                    approval.notes,
                    _iso(approval.requested_at),
                    _iso(approval.resolved_at),
                ),
            )
            connection.commit()
        return approval

    def resolve(
        self,
        run_id: str,
        step_id: str,
        status: ApprovalStatus,
        reviewer: str | None,
        notes: str | None,
    ) -> ApprovalRecord:
        pending = self.get_pending_for_step(run_id, step_id)
        if pending is None:
            raise ValueError("No pending approval found for the requested step")
        pending.status = status
        pending.reviewer = reviewer
        pending.notes = notes
        pending.resolved_at = _now()
        with connect(self._database_path) as connection:
            connection.execute(
                """
                UPDATE approvals
                SET status = ?, reviewer = ?, notes = ?, resolved_at = ?
                WHERE id = ?
                """,
                (
                    pending.status,
                    pending.reviewer,
                    pending.notes,
                    _iso(pending.resolved_at),
                    pending.id,
                ),
            )
            connection.commit()
        return pending

    def latest_by_run(self, run_id: str) -> ApprovalRecord | None:
        with connect(self._database_path) as connection:
            row = connection.execute(
                "SELECT * FROM approvals WHERE run_id = ? ORDER BY requested_at DESC LIMIT 1",
                (run_id,),
            ).fetchone()
        return self._hydrate_approval(row) if row else None

    def _hydrate_approval(self, row: Any) -> ApprovalRecord:
        return ApprovalRecord(
            id=row["id"],
            run_id=row["run_id"],
            step_id=row["step_id"],
            status=ApprovalStatus(row["status"]),
            reviewer=row["reviewer"],
            notes=row["notes"],
            requested_at=datetime.fromisoformat(row["requested_at"]),
            resolved_at=_parse_datetime(row["resolved_at"]),
        )


class SettingsRepository:
    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path

    def get(self, key: str) -> SettingRecord | None:
        with connect(self._database_path) as connection:
            row = connection.execute("SELECT * FROM settings WHERE key = ?", (key,)).fetchone()
        if row is None:
            return None
        return SettingRecord(
            key=row["key"],
            value=json.loads(row["value_json"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    def get_all(self) -> list[SettingRecord]:
        with connect(self._database_path) as connection:
            rows = connection.execute("SELECT * FROM settings ORDER BY key").fetchall()
        return [
            SettingRecord(
                key=row["key"],
                value=json.loads(row["value_json"]),
                updated_at=datetime.fromisoformat(row["updated_at"]),
            )
            for row in rows
        ]

    def set(self, key: str, value: dict[str, Any]) -> SettingRecord:
        record = SettingRecord(key=key, value=value, updated_at=_now())
        with connect(self._database_path) as connection:
            connection.execute(
                """
                INSERT INTO settings (key, value_json, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                  value_json = excluded.value_json,
                  updated_at = excluded.updated_at
                """,
                (record.key, json.dumps(record.value), _iso(record.updated_at)),
            )
            connection.commit()
        return record
