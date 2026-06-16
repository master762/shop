from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "shoe_shop.db"
SQL_DIR = Path(__file__).resolve().parent / "sql"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _table_exists(conn: sqlite3.Connection, table_name: str) -> bool:
    cursor = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,),
    )
    return cursor.fetchone() is not None


def _execute_script(conn: sqlite3.Connection, script_path: Path) -> None:
    sql = script_path.read_text(encoding="utf-8")
    for statement in sql.split(";"):
        trimmed = statement.strip()
        if trimmed:
            conn.execute(trimmed)


def init_database() -> None:
    with get_connection() as conn:
        if _table_exists(conn, "users"):
            return
        _execute_script(conn, SQL_DIR / "schema.sql")
        _execute_script(conn, SQL_DIR / "test_data.sql")
        conn.commit()
        print("База данных инициализирована")
