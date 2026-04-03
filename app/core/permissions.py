"""Role, record type, and permission mapping declarations."""

from enum import Enum


class UserRole(str, Enum):
    """Supported user roles in the system."""

    VIEWER = "viewer"
    ANALYST = "analyst"
    ADMIN = "admin"


class RecordType(str, Enum):
    """Supported financial record types."""

    INCOME = "income"
    EXPENSE = "expense"


ROLE_PERMISSIONS = {
    UserRole.VIEWER: {"records:read", "dashboard:read"},
    UserRole.ANALYST: {"records:read", "dashboard:read"},
    UserRole.ADMIN: {
        "records:read",
        "records:create",
        "records:update",
        "records:delete",
        "dashboard:read",
        "users:manage",
    },
}


def has_permission(role: UserRole, permission: str) -> bool:
    """Return True when a role has the requested permission."""

    return permission in ROLE_PERMISSIONS.get(role, set())
