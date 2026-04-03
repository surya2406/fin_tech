from app.api.dependencies import permission_error_message
from app.core.permissions import UserRole, has_permission


def test_has_permission_viewer_read_only() -> None:
    """Viewer should read records but not create records."""
    assert has_permission(UserRole.VIEWER, "records:read") is True
    assert has_permission(UserRole.VIEWER, "records:create") is False


def test_permission_error_message_for_admin_only_action() -> None:
    """Admin-only permissions should return explicit admin guidance."""
    message = permission_error_message("records:create", UserRole.VIEWER)
    assert message == "Need admin access to create records"


def test_permission_error_message_generic_fallback() -> None:
    """Unknown permission should include role and missing permission text."""
    message = permission_error_message("dashboard:export", UserRole.ANALYST)
    assert "Access denied for role 'analyst'" in message
    assert "Missing permission: dashboard:export" in message
