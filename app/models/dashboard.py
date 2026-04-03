"""Pydantic models used by dashboard summary endpoints."""

from pydantic import BaseModel


class CategoryTotal(BaseModel):
    """Aggregated amount for a single category."""

    category: str
    total: float


class MonthlyTrend(BaseModel):
    """Income-expense trend values for a month bucket."""

    period: str
    total_income: float
    total_expense: float
    net_balance: float


class DashboardSummary(BaseModel):
    """Complete dashboard summary payload for analytics views."""

    total_income: float
    total_expense: float
    net_balance: float
    category_wise_totals: list[CategoryTotal]
    recent_activity: list[dict]
    monthly_trends: list[MonthlyTrend]
