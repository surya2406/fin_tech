import asyncio
import sqlite3
from pathlib import Path

import pytest

from app.db import database


def test_ensure_column_adds_missing_column(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Missing SQLite columns should be added during migration."""
    db_file = tmp_path / "legacy.db"
    monkeypatch.setattr(database, "DB_PATH", db_file)

    with sqlite3.connect(db_file) as conn:
        conn.execute(
            """
            CREATE TABLE financial_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                type TEXT NOT NULL,
                category TEXT NOT NULL,
                record_date TEXT NOT NULL,
                notes TEXT,
                created_by INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT
            )
            """
        )
        conn.commit()

    asyncio.run(
        database._ensure_column(  # type: ignore[attr-defined]
            "financial_records",
            "is_deleted",
            "INTEGER NOT NULL DEFAULT 0",
        )
    )

    with sqlite3.connect(db_file) as conn:
        columns = [
            row[1]
            for row in conn.execute("PRAGMA table_info(financial_records)")
        ]

    assert "is_deleted" in columns
