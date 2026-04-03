from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.db import database
from app.main import app


@pytest.fixture()
def temp_db_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point database module to an isolated sqlite file per test."""
    db_file = tmp_path / "finance_test.db"
    monkeypatch.setattr(database, "DB_PATH", db_file)
    return db_file


@pytest.fixture()
def client(temp_db_path: Path) -> TestClient:
    """Create test client with startup event using isolated database."""
    with TestClient(app) as test_client:
        yield test_client
