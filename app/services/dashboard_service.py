"""Business logic for aggregated dashboard analytics."""

from app.db.database import fetch_all, fetch_one
from app.models.dashboard import CategoryTotal, DashboardSummary, MonthlyTrend


async def get_dashboard_summary() -> DashboardSummary:
    """Build summary metrics, category totals, recent activity, and trends."""

    income_row = await fetch_one(
        "SELECT COALESCE(SUM(amount), 0) AS total FROM financial_records "
        "WHERE type = 'income' AND is_deleted = 0"
    )
    expense_row = await fetch_one(
        "SELECT COALESCE(SUM(amount), 0) AS total FROM financial_records "
        "WHERE type = 'expense' AND is_deleted = 0"
    )

    total_income = float(income_row["total"])
    total_expense = float(expense_row["total"])
    net_balance = total_income - total_expense

    category_rows = await fetch_all(
        """
        SELECT category, ROUND(SUM(amount), 2) AS total
        FROM financial_records
        WHERE is_deleted = 0
        GROUP BY category
        ORDER BY total DESC
        """
    )

    recent_rows = await fetch_all(
        """
        SELECT id, amount, type, category, record_date, notes, created_at
        FROM financial_records
        WHERE is_deleted = 0
        ORDER BY record_date DESC, id DESC
        LIMIT 10
        """
    )

    trend_rows = await fetch_all(
        """
        SELECT
            strftime('%Y-%m', record_date) AS period,
            ROUND(
                SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END),
                2
            ) AS total_income,
            ROUND(
                SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END),
                2
            ) AS total_expense
        FROM financial_records
        WHERE is_deleted = 0
        GROUP BY strftime('%Y-%m', record_date)
        ORDER BY period DESC
        LIMIT 12
        """
    )

    category_totals = [CategoryTotal(**row) for row in category_rows]
    monthly_trends = [
        MonthlyTrend(
            period=row["period"],
            total_income=float(row["total_income"]),
            total_expense=float(row["total_expense"]),
            net_balance=float(row["total_income"] - row["total_expense"]),
        )
        for row in trend_rows
    ]

    return DashboardSummary(
        total_income=total_income,
        total_expense=total_expense,
        net_balance=net_balance,
        category_wise_totals=category_totals,
        recent_activity=recent_rows,
        monthly_trends=monthly_trends,
    )
