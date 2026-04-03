from fastapi.testclient import TestClient


def _seed_two_records(client: TestClient) -> None:
    """Create one income and one expense record for tests."""
    a = client.post(
        "/records",
        headers={"X-User-Id": "1"},
        json={
            "amount": 100000,
            "type": "income",
            "category": "Salary",
            "record_date": "2026-03-01",
            "notes": "salary",
        },
    )
    assert a.status_code == 201

    b = client.post(
        "/records",
        headers={"X-User-Id": "1"},
        json={
            "amount": 3500,
            "type": "expense",
            "category": "Groceries",
            "record_date": "2026-03-03",
            "notes": "food",
        },
    )
    assert b.status_code == 201


def test_get_record_success(client: TestClient) -> None:
    """Get created record by id."""
    created = client.post(
        "/records",
        headers={"X-User-Id": "1"},
        json={
            "amount": 500,
            "type": "expense",
            "category": "Transport",
            "record_date": "2026-04-01",
            "notes": "bus",
        },
    )
    assert created.status_code == 201
    record_id = created.json()["id"]

    fetched = client.get(f"/records/{record_id}", headers={"X-User-Id": "1"})
    assert fetched.status_code == 200
    assert fetched.json()["category"] == "Transport"


def test_get_record_not_found_returns_404(client: TestClient) -> None:
    """Missing record should return not found."""
    response = client.get("/records/9999", headers={"X-User-Id": "1"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Record not found"


def test_update_record_success(client: TestClient) -> None:
    """Admin should update record fields."""
    created = client.post(
        "/records",
        headers={"X-User-Id": "1"},
        json={
            "amount": 1200,
            "type": "expense",
            "category": "Utilities",
            "record_date": "2026-04-04",
            "notes": "eb",
        },
    )
    assert created.status_code == 201
    record_id = created.json()["id"]

    updated = client.put(
        f"/records/{record_id}",
        headers={"X-User-Id": "1"},
        json={"amount": 1400, "notes": "electric bill"},
    )
    assert updated.status_code == 200
    body = updated.json()
    assert body["amount"] == 1400
    assert body["notes"] == "electric bill"


def test_update_record_not_found_returns_404(client: TestClient) -> None:
    """Updating missing record should return not found."""
    response = client.put(
        "/records/9999",
        headers={"X-User-Id": "1"},
        json={"amount": 99},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Record not found"


def test_delete_record_success_and_then_not_found(client: TestClient) -> None:
    """Deleted record should not be retrievable."""
    created = client.post(
        "/records",
        headers={"X-User-Id": "1"},
        json={
            "amount": 700,
            "type": "expense",
            "category": "Health",
            "record_date": "2026-04-05",
            "notes": "medicine",
        },
    )
    assert created.status_code == 201
    record_id = created.json()["id"]

    deleted = client.delete(
        f"/records/{record_id}",
        headers={"X-User-Id": "1"},
    )
    assert deleted.status_code == 204

    fetch_again = client.get(
        f"/records/{record_id}",
        headers={"X-User-Id": "1"},
    )
    assert fetch_again.status_code == 404


def test_delete_record_not_found_returns_404(client: TestClient) -> None:
    """Deleting missing record should return not found."""
    response = client.delete("/records/9999", headers={"X-User-Id": "1"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Record not found"


def test_list_records_filters_and_pagination(client: TestClient) -> None:
    """Filters and pagination query params should work together."""
    _seed_two_records(client)

    filtered = client.get(
        "/records?type=expense&category=Groceries"
        "&start_date=2026-03-01&end_date=2026-03-31"
        "&limit=1&offset=0",
        headers={"X-User-Id": "1"},
    )
    assert filtered.status_code == 200
    rows = filtered.json()
    assert len(rows) == 1
    assert rows[0]["type"] == "expense"
    assert rows[0]["category"] == "Groceries"


def test_list_records_search_by_category_or_notes(client: TestClient) -> None:
    """Search query should match category or notes text."""
    _seed_two_records(client)

    response = client.get(
        "/records?search=salary",
        headers={"X-User-Id": "1"},
    )
    assert response.status_code == 200
    rows = response.json()
    assert len(rows) == 1
    assert rows[0]["category"] == "Salary"


def test_soft_deleted_record_is_excluded_from_list(client: TestClient) -> None:
    """Soft deleted records should not show up in listing results."""
    created = client.post(
        "/records",
        headers={"X-User-Id": "1"},
        json={
            "amount": 900,
            "type": "expense",
            "category": "Travel",
            "record_date": "2026-04-06",
            "notes": "taxi",
        },
    )
    assert created.status_code == 201
    record_id = created.json()["id"]

    deleted = client.delete(
        f"/records/{record_id}",
        headers={"X-User-Id": "1"},
    )
    assert deleted.status_code == 204

    listed = client.get("/records", headers={"X-User-Id": "1"})
    assert listed.status_code == 200
    assert all(item["id"] != record_id for item in listed.json())


def test_invalid_record_payload_returns_422(client: TestClient) -> None:
    """Invalid record payload should fail validation."""
    response = client.post(
        "/records",
        headers={"X-User-Id": "1"},
        json={
            "amount": -1,
            "type": "expense",
            "category": "X",
            "record_date": "bad-date",
            "notes": "n",
        },
    )
    assert response.status_code == 422
