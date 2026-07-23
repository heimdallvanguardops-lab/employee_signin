import os
from contextlib import contextmanager
from typing import Any

import psycopg
from psycopg.rows import dict_row


def database_url() -> str:
    value = os.getenv("ATLAS_DATABASE_URL", "").strip()
    if not value:
        raise RuntimeError("ATLAS_DATABASE_URL is not configured. Copy .env.example to .env and update it.")
    return value


@contextmanager
def connection():
    conn = psycopg.connect(database_url(), row_factory=dict_row)
    try:
        yield conn
    finally:
        conn.close()


def fetch_all(sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return list(cur.fetchall())


def fetch_one(sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchone()


def execute(sql: str, params: tuple[Any, ...] = ()) -> None:
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()


def execute_fetch_one(sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
    """Execute a write query and return a single row (for RETURNING clauses)."""
    with connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
        conn.commit()
        return row
