"""Pydantic models for financial record request and response payloads."""

from datetime import date, datetime

from pydantic import BaseModel, Field

from app.core.permissions import RecordType


class FinancialRecordCreate(BaseModel):
    """Payload for creating a financial record.

    Example categories you can use while testing:
    - income: Salary, Freelance, Bonus, Interest, Rental
    - expense: Groceries, Rent, Utilities, Transport, Health
    """

    amount: float = Field(
        gt=0,
        description="Transaction amount. Must be greater than 0.",
        examples=[125000.5, 4200],
    )
    type: RecordType
    category: str = Field(
        min_length=2,
        max_length=100,
        description="Examples: Salary, Bonus, Groceries, Rent, Utilities",
        examples=["Salary", "Groceries"],
    )
    record_date: date = Field(
        description="Transaction date in YYYY-MM-DD format.",
        examples=["2026-04-01"],
    )
    notes: str | None = Field(
        default=None,
        max_length=500,
        description="Optional note/description for the transaction.",
        examples=["Monthly salary credit", "Weekly supermarket spend"],
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "amount": 125000.5,
                    "type": "income",
                    "category": "Salary",
                    "record_date": "2026-04-01",
                    "notes": "Monthly salary credit",
                },
                {
                    "amount": 4200,
                    "type": "expense",
                    "category": "Groceries",
                    "record_date": "2026-04-02",
                    "notes": "Weekly supermarket spend",
                },
            ]
        }
    }


class FinancialRecordUpdate(BaseModel):
    """Payload for updating an existing financial record.

    All fields are optional for partial update.
    """

    amount: float | None = Field(default=None, gt=0)
    type: RecordType | None = None
    category: str | None = Field(default=None, min_length=2, max_length=100)
    record_date: date | None = None
    notes: str | None = Field(default=None, max_length=500)


class FinancialRecordResponse(BaseModel):
    """Financial record representation returned by APIs."""

    id: int
    amount: float
    type: RecordType
    category: str
    record_date: date
    notes: str | None
    created_by: int
    created_at: datetime
    updated_at: datetime | None
