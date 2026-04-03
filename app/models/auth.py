"""Pydantic models for demo token authentication endpoints."""

from pydantic import BaseModel, Field

from app.core.permissions import UserRole


class AuthTokenRequest(BaseModel):
    """Payload used to create a demo access token."""

    username: str = Field(min_length=3, max_length=50)


class AuthTokenResponse(BaseModel):
    """Token response returned after successful authentication."""

    access_token: str
    token_type: str = "bearer"
    user_id: int
    role: UserRole
