"""Static configuration values for app metadata and SQLite path."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "finance.db"

APP_NAME = "Finance Dashboard API"
APP_VERSION = "1.0.0"
