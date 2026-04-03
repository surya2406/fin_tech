import pytest
from fastapi import HTTPException

from app.core.rate_limit import clear_rate_limits
from app.core.rate_limit import check_rate_limit


def setup_function() -> None:
    """Reset in-memory rate limit counters before each test."""

    clear_rate_limits()


def test_rate_limit_allows_requests_within_budget() -> None:
    """Requests inside the budget should be accepted."""
    identifier = "user:1:/records"
    check_rate_limit(
        identifier,
        limit=2,
        window_seconds=60,
        current_time=0,
    )
    check_rate_limit(
        identifier,
        limit=2,
        window_seconds=60,
        current_time=1,
    )


def test_rate_limit_blocks_when_budget_exceeded() -> None:
    """Requests beyond the budget should raise HTTP 429."""
    identifier = "user:2:/records"
    check_rate_limit(
        identifier,
        limit=2,
        window_seconds=60,
        current_time=0,
    )
    check_rate_limit(
        identifier,
        limit=2,
        window_seconds=60,
        current_time=1,
    )

    with pytest.raises(HTTPException) as exc_info:
        check_rate_limit(
            identifier,
            limit=2,
            window_seconds=60,
            current_time=2,
        )

    assert exc_info.value.status_code == 429
    assert (
        exc_info.value.detail
        == "Too many requests. Please try again later."
    )


def test_clear_rate_limits_resets_counters() -> None:
    """Clearing counters should allow the same identifier again."""
    identifier = "user:3:/records"
    check_rate_limit(identifier, limit=1, window_seconds=60, current_time=0)
    clear_rate_limits()
    check_rate_limit(identifier, limit=1, window_seconds=60, current_time=0)


def test_rate_limit_window_expires_allows_new_request() -> None:
    """Old entries outside the window should be discarded."""
    identifier = "user:4:/records"
    check_rate_limit(identifier, limit=1, window_seconds=60, current_time=0)
    check_rate_limit(identifier, limit=1, window_seconds=60, current_time=61)
