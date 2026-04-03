"""Async-friendly SQLite helpers and schema initialization."""

import asyncio
import sqlite3
from pathlib import Path
from typing import Any

from app.core.config import DB_PATH


def _connect() -> sqlite3.Connection:
    """Create a SQLite connection configured with dict-like rows."""

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def _execute_sync(query: str, params: tuple[Any, ...] = ()) -> int:
    """Execute a write query synchronously and return last inserted id."""

    with _connect() as conn:
        cursor = conn.execute(query, params)
        conn.commit()
        return cursor.lastrowid


def _fetch_one_sync(
    query: str,
    params: tuple[Any, ...] = (),
) -> dict[str, Any] | None:
    """Fetch a single row synchronously and convert it to dict."""

    with _connect() as conn:
        row = conn.execute(query, params).fetchone()
        return dict(row) if row else None


def _fetch_all_sync(
    query: str,
    params: tuple[Any, ...] = (),
) -> list[dict[str, Any]]:
    """Fetch all rows synchronously and convert them to dict list."""

    with _connect() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]


async def execute(query: str, params: tuple[Any, ...] = ()) -> int:
    """Run a write query in a thread to keep async handlers non-blocking."""

    return await asyncio.to_thread(_execute_sync, query, params)


async def fetch_one(
    query: str,
    params: tuple[Any, ...] = (),
) -> dict[str, Any] | None:
    """Run a single-row read query in a thread."""

    return await asyncio.to_thread(_fetch_one_sync, query, params)


async def fetch_all(
    query: str,
    params: tuple[Any, ...] = (),
) -> list[dict[str, Any]]:
    """Run a multi-row read query in a thread."""

    return await asyncio.to_thread(_fetch_all_sync, query, params)


async def init_db() -> None:
    """Create required tables and seed a default admin account."""

    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)

    await execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('viewer', 'analyst', 'admin')),
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """
    )

    await execute(
        """
        CREATE TABLE IF NOT EXISTS financial_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL CHECK(amount >= 0),
            type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
            category TEXT NOT NULL,
            record_date TEXT NOT NULL,
            notes TEXT,
            created_by INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT,
            is_deleted INTEGER NOT NULL DEFAULT 0,
            deleted_at TEXT,
            FOREIGN KEY(created_by) REFERENCES users(id)
        );
        """
    )

    await _ensure_column(
        "financial_records",
        "is_deleted",
        "INTEGER NOT NULL DEFAULT 0",
    )
    await _ensure_column(
        "financial_records",
        "deleted_at",
        "TEXT",
    )

    admin = await fetch_one(
        "SELECT id FROM users WHERE username = ?",
        ("admin",),
    )
    if not admin:
        await execute(
            "INSERT INTO users (username, role, is_active) VALUES (?, ?, ?)",
            ("admin", "admin", 1),
        )


async def _ensure_column(
    table_name: str,
    column_name: str,
    column_ddl: str,
) -> None:
    """Add a missing SQLite column when the database already exists."""

    columns = await fetch_all(f"PRAGMA table_info({table_name})")
    if any(column["name"] == column_name for column in columns):
        return
    await execute(
        f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_ddl}"
    )
