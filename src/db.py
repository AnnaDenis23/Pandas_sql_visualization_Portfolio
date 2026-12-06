"""SQLite access with the canonical views from ``sql/views.sql`` preloaded."""

import sqlite3
from pathlib import Path

import pandas as pd

from src.config import DB_PATH, SQL_DIR


def load_sql(name: str) -> str:
    """Read a named query file from the ``sql/`` directory."""
    path = SQL_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"SQL file not found: {path}")
    return path.read_text(encoding="utf-8")


def open_connection(path: Path | str = DB_PATH, *, with_views: bool = True) -> sqlite3.Connection:
    """Open the database and register the shared TEMP views.

    The views live in ``sql/views.sql`` so that every notebook computes
    ``delta_hours`` the same way instead of redefining the formula.
    """
    connection = sqlite3.connect(path)
    if with_views:
        connection.executescript(load_sql("views.sql"))
    return connection


def read_sql(sql: str, connection: sqlite3.Connection | None = None, params=None) -> pd.DataFrame:
    """Run a query and return a DataFrame, opening its own connection when needed."""
    if connection is not None:
        return pd.read_sql_query(sql, connection, params=params)

    with sqlite3.connect(DB_PATH) as own_connection:
        own_connection.executescript(load_sql("views.sql"))
        return pd.read_sql_query(sql, own_connection, params=params)
