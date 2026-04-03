"""Authentication, authorization, and rate-limit dependencies."""

from fastapi import Depends, Header, HTTPException, Request, status

from app.core.auth import resolve_user_id_from_token
from app.core.rate_limit import check_rate_limit
from app.core.permissions import UserRole, has_permission
from app.services.user_service import get_user_by_id


ADMIN_ONLY_PERMISSIONS = {
    "records:create": "Need admin access to create records",
    "records:update": "Need admin access to update records",
    "records:delete": "Need admin access to delete records",
    "users:manage": "Need admin access to manage users",
}


def permission_error_message(permission: str, role: UserRole) -> str:
    """Return readable access-denied message for a missing permission."""

    if permission in ADMIN_ONLY_PERMISSIONS:
        return ADMIN_ONLY_PERMISSIONS[permission]
    return (
        f"Access denied for role '{role.value}'. "
        f"Missing permission: {permission}"
    )


async def get_current_user(
    authorization: str | None = Header(default=None),
    x_user_id: int | None = Header(default=None, alias="X-User-Id"),
) -> dict:
    """Resolve current user from request header and ensure active status."""

    user_id = x_user_id
    if authorization:
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization header",
            )
        user_id = resolve_user_id_from_token(token)
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid access token",
            )

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    user = await get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user",
        )
    if not bool(user["is_active"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is inactive",
        )
    return user


async def rate_limit_request(request: Request) -> None:
    """Apply a simple IP-based rate limit for unauthenticated routes."""

    client_host = request.client.host if request.client else "anonymous"
    check_rate_limit(f"ip:{client_host}:{request.url.path}")


async def rate_limit_user(
    request: Request,
    user: dict = Depends(get_current_user),
) -> None:
    """Apply a per-user rate limit for authenticated routes."""

    check_rate_limit(f"user:{user['id']}:{request.url.path}")


def require_permission(permission: str):
    """Factory dependency that validates role permissions for an endpoint."""

    async def checker(user: dict = Depends(get_current_user)) -> dict:
        role = UserRole(user["role"])
        if not has_permission(role, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=permission_error_message(permission, role),
            )
        return user

    return checker
