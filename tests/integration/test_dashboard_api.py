from fastapi.testclient import TestClient


def test_dashboard_summary_empty_data(client: TestClient) -> None:
    """Dashboard summary should return zeroed totals on empty dataset."""
    response = client.get("/dashboard/summary", headers={"X-User-Id": "1"})
    assert response.status_code == 200
    body = response.json()
    assert body["total_income"] == 0
    assert body["total_expense"] == 0
    assert body["net_balance"] == 0
    assert body["category_wise_totals"] == []
    assert body["recent_activity"] == []
    assert body["monthly_trends"] == []


def test_dashboard_summary_with_data(
    client: TestClient,
) -> None:
    """Dashboard summary should aggregate totals and trends."""
    seed_payloads = [
        {
            "amount": 100000,
            "type": "income",
            "category": "Salary",
            "record_date": "2026-02-01",
            "notes": "salary",
        },
        {
            "amount": 5000,
            "type": "expense",
            "category": "Rent",
            "record_date": "2026-02-02",
            "notes": "rent",
        },
        {
            "amount": 15000,
            "type": "income",
            "category": "Freelance",
            "record_date": "2026-03-03",
            "notes": "project",
        },
    ]

    for item in seed_payloads:
        created = client.post(
            "/records",
            headers={"X-User-Id": "1"},
            json=item,
        )
        assert created.status_code == 201

    response = client.get("/dashboard/summary", headers={"X-User-Id": "1"})
    assert response.status_code == 200
    body = response.json()

    assert body["total_income"] == 115000
    assert body["total_expense"] == 5000
    assert body["net_balance"] == 110000
    assert len(body["category_wise_totals"]) >= 2
    assert len(body["recent_activity"]) == 3
    assert len(body["monthly_trends"]) >= 2


def test_viewer_can_read_dashboard_summary(client: TestClient) -> None:
    """Viewer should have dashboard read access."""
    create_viewer = client.post(
        "/users",
        headers={"X-User-Id": "1"},
        json={"username": "dash_viewer", "role": "viewer"},
    )
    assert create_viewer.status_code == 201
    viewer_id = create_viewer.json()["id"]

    response = client.get(
        "/dashboard/summary",
        headers={"X-User-Id": str(viewer_id)},
    )
    assert response.status_code == 200


def test_dashboard_summary_ignores_deleted_records(client: TestClient) -> None:
    """Dashboard summary should exclude soft deleted records."""
    created = client.post(
        "/records",
        headers={"X-User-Id": "1"},
        json={
            "amount": 7500,
            "type": "income",
            "category": "Bonus",
            "record_date": "2026-04-07",
            "notes": "one time bonus",
        },
    )
    assert created.status_code == 201
    record_id = created.json()["id"]

    deleted = client.delete(
        f"/records/{record_id}",
        headers={"X-User-Id": "1"},
    )
    assert deleted.status_code == 204

    response = client.get("/dashboard/summary", headers={"X-User-Id": "1"})
    assert response.status_code == 200
    body = response.json()
    assert body["total_income"] == 0
    assert all(item["id"] != record_id for item in body["recent_activity"])
