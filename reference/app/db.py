"""Database access with row-level security (ENV-04, ENV-16, SEC-09).

Every query made on behalf of a user goes through ``user_transaction``. It
opens a transaction and tells PostgreSQL who the user is with
transaction-local settings. The row-level security policies in
``db/001_schema.sql`` read those settings, so a query that forgets a WHERE
clause still returns only the rows the user is entitled to.

The settings are transaction-local (third argument of ``set_config`` is
true), so they cannot leak to another request through the connection pool.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

_pool: ConnectionPool | None = None


def init_pool(database_url: str, max_size: int, timeout: float = 5.0) -> None:
    global _pool
    close_pool()
    _pool = ConnectionPool(
        database_url,
        min_size=1,
        max_size=max_size,
        timeout=timeout,
        kwargs={"row_factory": dict_row, "connect_timeout": 5},
        open=False,
    )


def close_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


def _get_pool() -> ConnectionPool:
    if _pool is None:
        raise RuntimeError("Database pool is not initialized")
    if _pool.closed:
        _pool.open()
    return _pool


@contextmanager
def user_transaction(user: dict) -> Iterator[psycopg.Connection]:
    """Yield a connection inside a transaction scoped to ``user``.

    Commits on success and rolls back completely on any exception (SEC-28).
    """
    departments = ",".join(user.get("departments", []))
    with _get_pool().connection() as conn:
        conn.execute(
            "SELECT set_config('app.user_id', %s, true), set_config('app.departments', %s, true)",
            (user["sub"], departments),
        )
        yield conn


def is_healthy() -> bool:
    try:
        with _get_pool().connection() as conn:
            conn.execute("SELECT 1")
        return True
    except Exception:  # health checks report failure, they do not raise
        return False
