"""SQLite connection and schema setup (uses parameterized SQL in callers)."""
import os
import sqlite3
from pathlib import Path
from typing import Iterator

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = Path(os.getenv("NOMNOM_DB_PATH", str(PROJECT_ROOT / "data" / "nomnom.db")))
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"


def connect_db(db_path: Path | None = None) -> sqlite3.Connection:
    path = Path(db_path) if db_path is not None else DATABASE_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: Path | None = None) -> None:
    conn = connect_db(db_path)
    try:
        with conn:
            conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    finally:
        conn.close()


def get_db() -> Iterator[sqlite3.Connection]:
    conn = connect_db()
    try:
        yield conn
    finally:
        conn.close()
