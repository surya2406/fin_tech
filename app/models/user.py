"""Pydantic models for user create, update, and response payloads."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.core.permissions import UserRole


class UserCreate(BaseModel):
    """Payload for creating a new user."""

    username: str = Field(min_length=3, max_length=50)
    role: UserRole


class UserUpdate(BaseModel):
    """Payload for partial updates to user role or active status."""

    role: UserRole | None = None
    is_active: bool | None = None


class UserResponse(BaseModel):
    """User details returned by API endpoints."""

    id: int
    username: str
    role: UserRole
    is_active: bool
    created_at: datetime
