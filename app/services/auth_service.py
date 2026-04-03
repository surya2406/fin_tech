"""Business logic for demo token authentication."""

from fastapi import HTTPException, status

from app.core.auth import issue_access_token
from app.models.auth import AuthTokenResponse
from app.services.user_service import get_user_by_username


async def create_access_token(username: str) -> AuthTokenResponse:
    """Validate a username and return a bearer token for the active user."""

    user = await get_user_by_username(username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username",
        )

    if not bool(user["is_active"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is inactive",
        )

    token = issue_access_token(user["id"])
    return AuthTokenResponse(
        access_token=token,
        user_id=user["id"],
        role=user["role"],
    )
