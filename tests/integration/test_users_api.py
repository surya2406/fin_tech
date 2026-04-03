from fastapi.testclient import TestClient


def test_create_duplicate_user_returns_409(client: TestClient) -> None:
    """Creating a user with existing username should fail with conflict."""
    first = client.post(
        "/users",
        headers={"X-User-Id": "1"},
        json={"username": "same_name", "role": "viewer"},
    )
    assert first.status_code == 201

    second = client.post(
        "/users",
        headers={"X-User-Id": "1"},
        json={"username": "same_name", "role": "analyst"},
    )
    assert second.status_code == 409
    assert second.json()["detail"] == "Username already exists"


def test_list_users_as_admin_success(client: TestClient) -> None:
    """Admin should be able to list users."""
    response = client.get("/users", headers={"X-User-Id": "1"})
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) >= 1


def test_update_user_success(client: TestClient) -> None:
    """Admin should update role and active status for a user."""
    created = client.post(
        "/users",
        headers={"X-User-Id": "1"},
        json={"username": "update_user", "role": "viewer"},
    )
    assert created.status_code == 201
    user_id = created.json()["id"]

    updated = client.patch(
        f"/users/{user_id}",
        headers={"X-User-Id": "1"},
        json={"role": "analyst", "is_active": True},
    )
    assert updated.status_code == 200
    body = updated.json()
    assert body["role"] == "analyst"
    assert body["is_active"] is True


def test_update_user_not_found_returns_404(client: TestClient) -> None:
    """Updating a missing user id should return not found."""
    response = client.patch(
        "/users/9999",
        headers={"X-User-Id": "1"},
        json={"role": "viewer"},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
