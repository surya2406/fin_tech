"""Business logic for user management operations."""

from fastapi import HTTPException, status

from app.db.database import execute, fetch_all, fetch_one
from app.models.user import UserCreate, UserResponse, UserUpdate


async def create_user(payload: UserCreate) -> UserResponse:
    """Create a new user if username is unique."""

    existing = await fetch_one(
        "SELECT id FROM users WHERE username = ?",
        (payload.username,),
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists",
        )

    user_id = await execute(
        "INSERT INTO users (username, role, is_active) VALUES (?, ?, ?)",
        (payload.username, payload.role.value, 1),
    )
    row = await fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))
    return UserResponse(**row)


async def list_users() -> list[UserResponse]:
    """Return all users sorted by most recent id first."""

    rows = await fetch_all("SELECT * FROM users ORDER BY id DESC")
    return [UserResponse(**row) for row in rows]


async def get_user_by_username(username: str) -> dict | None:
    """Fetch raw user row by username for authentication flows."""

    return await fetch_one(
        "SELECT * FROM users WHERE username = ?",
        (username,),
    )


async def update_user(user_id: int, payload: UserUpdate) -> UserResponse:
    """Update role and/or active state for a user."""

    current = await fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))
    if not current:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    new_role = (
        payload.role.value if payload.role is not None else current["role"]
    )
    new_active = (
        int(payload.is_active)
        if payload.is_active is not None
        else current["is_active"]
    )

    await execute(
        "UPDATE users SET role = ?, is_active = ? WHERE id = ?",
        (new_role, new_active, user_id),
    )
    row = await fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))
    return UserResponse(**row)


async def get_user_by_id(user_id: int) -> dict | None:
    """Fetch raw user row by id for auth dependency checks."""

    return await fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))
