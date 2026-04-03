"""Simple in-memory fixed-window rate limiting helpers."""

from collections import defaultdict, deque
from threading import Lock
from time import time

from fastapi import HTTPException, status


DEFAULT_RATE_LIMIT = 100
DEFAULT_RATE_LIMIT_WINDOW_SECONDS = 60

_REQUEST_LOG: dict[str, deque[float]] = defaultdict(deque)
_LOCK = Lock()


def check_rate_limit(
    identifier: str,
    limit: int = DEFAULT_RATE_LIMIT,
    window_seconds: int = DEFAULT_RATE_LIMIT_WINDOW_SECONDS,
    current_time: float | None = None,
) -> None:
    """Raise HTTP 429 when the identifier exceeds its request budget."""

    now = time() if current_time is None else current_time
    with _LOCK:
        bucket = _REQUEST_LOG[identifier]
        while bucket and now - bucket[0] >= window_seconds:
            bucket.popleft()

        if len(bucket) >= limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please try again later.",
            )

        bucket.append(now)


def clear_rate_limits() -> None:
    """Clear all cached rate limit counters for test isolation."""

    with _LOCK:
        _REQUEST_LOG.clear()
