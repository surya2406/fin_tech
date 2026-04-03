"""User management API routes with admin-only access."""

from fastapi import APIRouter, Depends, status

from app.api.dependencies import rate_limit_user
from app.api.dependencies import require_permission
from app.models.user import UserCreate, UserResponse, UserUpdate
from app.services.user_service import create_user, list_users, update_user


router = APIRouter(dependencies=[Depends(rate_limit_user)])


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_user_api(
    payload: UserCreate,
    _: dict = Depends(require_permission("users:manage")),
) -> UserResponse:
    """Create a user account with assigned role."""

    return await create_user(payload)


@router.get("", response_model=list[UserResponse])
async def list_users_api(
    _: dict = Depends(require_permission("users:manage")),
) -> list[UserResponse]:
    """List all registered users."""

    return await list_users()


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user_api(
    user_id: int,
    payload: UserUpdate,
    _: dict = Depends(require_permission("users:manage")),
) -> UserResponse:
    """Update role or active state for a target user."""

    return await update_user(user_id, payload)
