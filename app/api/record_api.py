"""Financial record API routes with role-based access guards."""

from datetime import date

from fastapi import APIRouter, Depends, Query, status

from app.api.dependencies import require_permission
from app.api.dependencies import rate_limit_user
from app.models.record import (
    FinancialRecordCreate,
    FinancialRecordResponse,
    FinancialRecordUpdate,
)
from app.services.record_service import (
    create_record,
    delete_record,
    get_record,
    list_records,
    update_record,
)

router = APIRouter(dependencies=[Depends(rate_limit_user)])


@router.post(
    "",
    response_model=FinancialRecordResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_record_api(
    payload: FinancialRecordCreate,
    user: dict = Depends(require_permission("records:create")),
) -> FinancialRecordResponse:
    """Create a financial record (admin only).

    Example payloads for testing:
    1) Income:
         {
             "amount": 125000.5,
             "type": "income",
             "category": "Salary",
             "record_date": "2026-04-01",
             "notes": "Monthly salary credit"
         }
    2) Expense:
         {
             "amount": 4200,
             "type": "expense",
             "category": "Groceries",
             "record_date": "2026-04-02",
             "notes": "Weekly supermarket spend"
         }
    """

    return await create_record(payload, created_by=user["id"])


@router.get("", response_model=list[FinancialRecordResponse])
async def list_records_api(
    record_type: str | None = Query(
        default=None,
        alias="type",
        description="Filter by transaction type: income or expense",
        examples=["income", "expense"],
    ),
    category: str | None = Query(
        default=None,
        description="Filter by category, e.g. Salary or Groceries",
        examples=["Salary", "Groceries", "Rent"],
    ),
    search: str | None = Query(
        default=None,
        description="Search category or notes text",
        examples=["salary", "groceries"],
    ),
    start_date: date | None = Query(
        default=None,
        description="Include records from this date (YYYY-MM-DD)",
        examples=["2026-04-01"],
    ),
    end_date: date | None = Query(
        default=None,
        description="Include records up to this date (YYYY-MM-DD)",
        examples=["2026-04-30"],
    ),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    _: dict = Depends(require_permission("records:read")),
) -> list[FinancialRecordResponse]:
    """List records with optional filters and pagination.

    Example query:
    /records?type=expense&category=Groceries&start_date=2026-04-01
    &end_date=2026-04-30&limit=20&offset=0
    """

    return await list_records(
        record_type=record_type,
        category=category,
        search=search,
        start_date=start_date.isoformat() if start_date else None,
        end_date=end_date.isoformat() if end_date else None,
        limit=limit,
        offset=offset,
    )


@router.get("/{record_id}", response_model=FinancialRecordResponse)
async def get_record_api(
    record_id: int,
    _: dict = Depends(require_permission("records:read")),
) -> FinancialRecordResponse:
    """Fetch a single financial record by id."""

    return await get_record(record_id)


@router.put("/{record_id}", response_model=FinancialRecordResponse)
async def update_record_api(
    record_id: int,
    payload: FinancialRecordUpdate,
    _: dict = Depends(require_permission("records:update")),
) -> FinancialRecordResponse:
    """Update an existing financial record (admin only)."""

    return await update_record(record_id, payload)


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_record_api(
    record_id: int,
    _: dict = Depends(require_permission("records:delete")),
) -> None:
    """Delete a financial record (admin only)."""

    await delete_record(record_id)
