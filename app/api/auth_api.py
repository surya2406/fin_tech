"""Authentication API routes for issuing demo bearer tokens."""

from fastapi import APIRouter, Depends

from app.api.dependencies import rate_limit_request
from app.models.auth import AuthTokenRequest, AuthTokenResponse
from app.services.auth_service import create_access_token

router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
    dependencies=[Depends(rate_limit_request)],
)


@router.post("/token", response_model=AuthTokenResponse)
async def create_token_api(payload: AuthTokenRequest) -> AuthTokenResponse:
    """Issue a bearer token for an active user."""

    return await create_access_token(payload.username)
