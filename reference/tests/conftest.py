"""Test fixtures.

Tests that need PostgreSQL run when TEST_DATABASE_ADMIN_URL is set (CI sets
it to a service container). It must point to an empty database and a role
that may create roles and tables. The fixtures create the runtime role and
apply the schema, then the application connects as the runtime role, exactly
as in production.
"""

from __future__ import annotations

import os
import time
from pathlib import Path

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from app import create_app, db
from app.config import load_settings

SCHEMA = Path(__file__).resolve().parents[1] / "db" / "001_schema.sql"
ADMIN_URL = os.environ.get("TEST_DATABASE_ADMIN_URL")
RUNTIME_PASSWORD = "test-only-runtime-password"

BASE_ENV = {
    "SECRET_KEY": "test-only-secret-key-0123456789abcdef",
    "DATABASE_URL": "postgresql://app_runtime:unused@127.0.0.1:1/unused",
    "OIDC_ISSUER": "https://idp.example.test/tenant/v2.0",
    "OIDC_CLIENT_ID": "test-client",
    "OIDC_CLIENT_SECRET": "test-only-client-secret",
    "DB_POOL_TIMEOUT_SECONDS": "0.5",
}


def _runtime_url() -> str:
    params = conninfo_to_dict(ADMIN_URL)
    params.update(user="app_runtime", password=RUNTIME_PASSWORD)
    return make_conninfo(**params)


@pytest.fixture(scope="session")
def database() -> str:
    if not ADMIN_URL:
        pytest.skip("TEST_DATABASE_ADMIN_URL is not set")
    with psycopg.connect(ADMIN_URL, autocommit=True) as conn:
        conn.execute("DROP TABLE IF EXISTS purchase_request")
        conn.execute("DROP ROLE IF EXISTS app_runtime")
        conn.execute(
            sql.SQL(
                "CREATE ROLE app_runtime LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE "
                "NOBYPASSRLS PASSWORD {}"
            ).format(sql.Literal(RUNTIME_PASSWORD))
        )
        conn.execute(SCHEMA.read_text())
    return _runtime_url()


@pytest.fixture
def app(request):
    env = dict(BASE_ENV)
    if "database" in request.fixturenames:
        env["DATABASE_URL"] = request.getfixturevalue("database")
    application = create_app(load_settings(env))
    application.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    yield application
    db.close_pool()


@pytest.fixture
def client(app):
    return app.test_client()


def sign_in(client, sub: str, roles: list[str], departments: list[str]) -> None:
    """Put a user in the session, as the OIDC callback would."""
    with client.session_transaction(base_url="https://localhost") as session:
        session["user"] = {
            "sub": sub,
            "name": sub,
            "roles": roles,
            "departments": departments,
        }
        session["last_seen"] = time.time()


@pytest.fixture
def clean_table(database):
    if ADMIN_URL:
        with psycopg.connect(ADMIN_URL, autocommit=True) as conn:
            conn.execute("TRUNCATE purchase_request RESTART IDENTITY")
