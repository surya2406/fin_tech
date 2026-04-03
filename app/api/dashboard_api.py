"""Dashboard analytics API routes."""

from fastapi import APIRouter, Depends

from app.api.dependencies import rate_limit_user
from app.api.dependencies import require_permission
from app.models.dashboard import DashboardSummary
from app.services.dashboard_service import get_dashboard_summary

router = APIRouter(dependencies=[Depends(rate_limit_user)])


@router.get("/summary", response_model=DashboardSummary)
async def dashboard_summary_api(
    _: dict = Depends(require_permission("dashboard:read")),
) -> DashboardSummary:
    """Return aggregate financial dashboard summary."""

    return await get_dashboard_summary()
