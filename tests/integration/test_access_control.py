from fastapi.testclient import TestClient


def _create_user(client: TestClient, username: str, role: str) -> int:
    """Create user through API and return generated user id."""
    response = client.post(
        "/users",
        headers={"X-User-Id": "1"},
        json={"username": username, "role": role},
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_viewer_cannot_create_record_needs_admin_message(
    client: TestClient,
) -> None:
    """Viewer creating records should get explicit admin access message."""
    viewer_id = _create_user(client, "viewer_user", "viewer")

    response = client.post(
        "/records",
        headers={"X-User-Id": str(viewer_id)},
        json={
            "amount": 1000,
            "type": "income",
            "category": "Salary",
            "record_date": "2026-04-01",
            "notes": "salary",
        },
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Need admin access to create records"


def test_analyst_cannot_manage_users_needs_admin_message(
    client: TestClient,
) -> None:
    """Analyst listing users should get explicit admin access message."""
    analyst_id = _create_user(client, "analyst_user", "analyst")

    response = client.get(
        "/users",
        headers={"X-User-Id": str(analyst_id)},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Need admin access to manage users"


def test_viewer_can_read_records(client: TestClient) -> None:
    """Viewer should be able to read records list."""
    viewer_id = _create_user(client, "viewer_user_2", "viewer")

    create_response = client.post(
        "/records",
        headers={"X-User-Id": "1"},
        json={
            "amount": 4200,
            "type": "expense",
            "category": "Groceries",
            "record_date": "2026-04-02",
            "notes": "weekly",
        },
    )
    assert create_response.status_code == 201

    list_response = client.get(
        "/records",
        headers={"X-User-Id": str(viewer_id)},
    )

    assert list_response.status_code == 200
    assert isinstance(list_response.json(), list)
    assert len(list_response.json()) >= 1
