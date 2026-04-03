"""Business logic for financial record CRUD and filtering."""

from datetime import datetime, timezone
from typing import Any

from fastapi import HTTPException, status

from app.db.database import execute, fetch_all, fetch_one
from app.models.record import (
    FinancialRecordCreate,
    FinancialRecordResponse,
    FinancialRecordUpdate,
)


async def create_record(
    payload: FinancialRecordCreate,
    created_by: int,
) -> FinancialRecordResponse:
    """Create a new financial record linked to the creator user id."""

    record_id = await execute(
        """
        INSERT INTO financial_records
        (amount, type, category, record_date, notes, created_by)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            payload.amount,
            payload.type.value,
            payload.category,
            payload.record_date.isoformat(),
            payload.notes,
            created_by,
        ),
    )
    row = await fetch_one(
        "SELECT * FROM financial_records WHERE id = ?",
        (record_id,),
    )
    return FinancialRecordResponse(**row)


async def list_records(
    record_type: str | None = None,
    category: str | None = None,
    search: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[FinancialRecordResponse]:
    """List records with optional filters and pagination."""

    clauses = ["is_deleted = 0"]
    params: list[Any] = []

    if record_type:
        clauses.append("type = ?")
        params.append(record_type)
    if category:
        clauses.append("category = ?")
        params.append(category)
    if search:
        clauses.append("(category LIKE ? OR notes LIKE ?)")
        search_value = f"%{search}%"
        params.extend([search_value, search_value])
    if start_date:
        clauses.append("record_date >= ?")
        params.append(start_date)
    if end_date:
        clauses.append("record_date <= ?")
        params.append(end_date)

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"""
        SELECT * FROM financial_records
        {where}
        ORDER BY record_date DESC, id DESC
        LIMIT ? OFFSET ?
    """
    params.extend([limit, offset])

    rows = await fetch_all(query, tuple(params))
    return [FinancialRecordResponse(**row) for row in rows]


async def get_record(record_id: int) -> FinancialRecordResponse:
    """Return a single financial record by id."""

    row = await fetch_one(
        "SELECT * FROM financial_records WHERE id = ? AND is_deleted = 0",
        (record_id,),
    )
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found",
        )
    return FinancialRecordResponse(**row)


async def update_record(
    record_id: int,
    payload: FinancialRecordUpdate,
) -> FinancialRecordResponse:
    """Apply partial updates to a financial record and return updated row."""

    current = await fetch_one(
        "SELECT * FROM financial_records WHERE id = ? AND is_deleted = 0",
        (record_id,),
    )
    if not current:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found",
        )

    amount = (
        payload.amount if payload.amount is not None else current["amount"]
    )
    r_type = (
        payload.type.value if payload.type is not None else current["type"]
    )
    category = (
        payload.category
        if payload.category is not None
        else current["category"]
    )
    record_date = (
        payload.record_date.isoformat()
        if payload.record_date is not None
        else current["record_date"]
    )
    notes = payload.notes if payload.notes is not None else current["notes"]

    await execute(
        """
        UPDATE financial_records
        SET amount = ?, type = ?, category = ?,
            record_date = ?, notes = ?, updated_at = ?
        WHERE id = ?
        """,
        (
            amount,
            r_type,
            category,
            record_date,
            notes,
            datetime.now(timezone.utc).isoformat(),
            record_id,
        ),
    )

    row = await fetch_one(
        "SELECT * FROM financial_records WHERE id = ? AND is_deleted = 0",
        (record_id,),
    )
    return FinancialRecordResponse(**row)


async def delete_record(record_id: int) -> None:
    """Soft delete a financial record by id if it exists."""

    current = await fetch_one(
        "SELECT id FROM financial_records WHERE id = ? AND is_deleted = 0",
        (record_id,),
    )
    if not current:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found",
        )
    await execute(
        """
        UPDATE financial_records
        SET is_deleted = 1, deleted_at = ?
        WHERE id = ?
        """,
        (datetime.now(timezone.utc).isoformat(), record_id),
    )
