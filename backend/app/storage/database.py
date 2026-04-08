from __future__ import annotations

import sqlite3
from pathlib import Path

from app.core.config import Settings


def connect(database_path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(database_path, detect_types=sqlite3.PARSE_DECLTYPES)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database(settings: Settings) -> None:
    database_path = settings.database_path
    database_path.parent.mkdir(parents=True, exist_ok=True)
    schema_path = Path(__file__).with_name("schema.sql")
    schema_sql = schema_path.read_text(encoding="utf-8")
    with connect(database_path) as connection:
        connection.executescript(schema_sql)
        connection.commit()

