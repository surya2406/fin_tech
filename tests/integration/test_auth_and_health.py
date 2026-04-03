from fastapi.testclient import TestClient


def test_health_endpoint(client: TestClient) -> None:
    """Health endpoint should return service status."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_missing_user_header_returns_422(client: TestClient) -> None:
    """Missing auth header should fail authentication."""
    response = client.get("/records")
    assert response.status_code == 401
    assert response.json()["detail"] == "Authentication required"


def test_invalid_user_id_returns_401(client: TestClient) -> None:
    """Unknown user id in header should return unauthorized."""
    response = client.get("/records", headers={"X-User-Id": "9999"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid user"


def test_token_auth_flow_allows_bearer_access(client: TestClient) -> None:
    """Bearer token issued by auth endpoint should authorize requests."""
    token_response = client.post(
        "/auth/token",
        json={"username": "admin"},
    )
    assert token_response.status_code == 200
    token_body = token_response.json()
    assert token_body["token_type"] == "bearer"

    response = client.get(
        "/records",
        headers={"Authorization": f"Bearer {token_body['access_token']}"},
    )
    assert response.status_code == 200


def test_invalid_bearer_header_returns_401(client: TestClient) -> None:
    """Malformed authorization header should be rejected."""
    response = client.get(
        "/records",
        headers={"Authorization": "Basic abc123"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid authorization header"


def test_invalid_bearer_token_returns_401(client: TestClient) -> None:
    """Unknown bearer token should be rejected."""
    response = client.get(
        "/records",
        headers={"Authorization": "Bearer invalid-token"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid access token"


def test_invalid_token_login_returns_401(client: TestClient) -> None:
    """Unknown username should not receive a bearer token."""
    response = client.post(
        "/auth/token",
        json={"username": "missing_user"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username"


def test_inactive_user_login_returns_403(client: TestClient) -> None:
    """Inactive users should be blocked from token login."""
    created = client.post(
        "/users",
        headers={"X-User-Id": "1"},
        json={"username": "inactive_token_user", "role": "viewer"},
    )
    assert created.status_code == 201
    user_id = created.json()["id"]

    deactivated = client.patch(
        f"/users/{user_id}",
        headers={"X-User-Id": "1"},
        json={"is_active": False},
    )
    assert deactivated.status_code == 200

    response = client.post(
        "/auth/token",
        json={"username": "inactive_token_user"},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "User is inactive"


def test_inactive_user_returns_403(client: TestClient) -> None:
    """Inactive users should be blocked before permission checks."""
    create_user = client.post(
        "/users",
        headers={"X-User-Id": "1"},
        json={"username": "inactive_user", "role": "viewer"},
    )
    assert create_user.status_code == 201
    user_id = create_user.json()["id"]

    deactivate = client.patch(
        f"/users/{user_id}",
        headers={"X-User-Id": "1"},
        json={"is_active": False},
    )
    assert deactivate.status_code == 200

    blocked = client.get("/records", headers={"X-User-Id": str(user_id)})
    assert blocked.status_code == 403
    assert blocked.json()["detail"] == "User is inactive"
