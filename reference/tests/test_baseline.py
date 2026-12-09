"""Checks that need no database: configuration, headers, sessions, CSRF."""

from __future__ import annotations

import time

import pytest

from app import create_app, db
from app.auth import user_from_claims
from app.config import ConfigError, load_settings

from .conftest import BASE_ENV, sign_in

HTTPS = "https://localhost"


REQUIRED = sorted(k for k in BASE_ENV if k != "DB_POOL_TIMEOUT_SECONDS")


@pytest.mark.parametrize("missing", REQUIRED)
def test_refuses_to_start_without_required_setting(missing):
    env = {k: v for k, v in BASE_ENV.items() if k != missing}
    with pytest.raises(ConfigError):
        load_settings(env)


def test_refuses_short_secret_key():
    with pytest.raises(ConfigError):
        load_settings({**BASE_ENV, "SECRET_KEY": "short"})


def test_refuses_non_https_issuer():
    with pytest.raises(ConfigError):
        load_settings({**BASE_ENV, "OIDC_ISSUER": "http://idp.example.test"})


def test_every_route_requires_sign_in_except_the_allowlist(app, client):
    public = {"main.healthz", "auth.login", "auth.callback", "auth.logout", "static"}
    for rule in app.url_map.iter_rules():
        if rule.endpoint in public:
            continue
        path = rule.rule.replace("<int:request_id>", "1")
        method = "GET" if "GET" in rule.methods else "POST"
        response = client.open(path, method=method, base_url=HTTPS)
        assert response.status_code in (302, 401), f"{method} {path} is reachable signed out"
        if response.status_code == 302:
            assert response.headers["Location"].endswith("/login")


def test_security_headers_are_set(client):
    response = client.get("/healthz", base_url=HTTPS)
    headers = response.headers
    assert "max-age=" in headers["Strict-Transport-Security"]
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert "frame-ancestors 'none'" in headers["Content-Security-Policy"]
    assert headers["Referrer-Policy"] == "no-referrer"
    assert headers["Cache-Control"] == "no-store"


def test_session_cookie_flags(client):
    sign_in(client, "user-a", ["Requester"], ["finance"])
    response = client.post("/requests", data={}, base_url=HTTPS)
    cookie = response.headers.get("Set-Cookie", "")
    assert cookie.startswith("__Host-session=")
    for flag in ("Secure", "HttpOnly", "SameSite=Lax", "Path=/"):
        assert flag in cookie


def test_idle_session_expires(app, client):
    sign_in(client, "user-a", ["Requester"], ["finance"])
    with client.session_transaction(base_url=HTTPS) as session:
        session["last_seen"] = time.time() - 31 * 60
    response = client.get("/", base_url=HTTPS)
    assert response.status_code == 302


def test_role_is_enforced_on_the_server(client):
    sign_in(client, "user-a", ["Requester"], ["finance"])
    response = client.post("/requests/1/approve", base_url=HTTPS)
    assert response.status_code == 403


def test_state_change_without_csrf_token_is_rejected():
    app = create_app(load_settings(BASE_ENV))
    app.config.update(TESTING=True)  # CSRF protection left on
    client = app.test_client()
    sign_in(client, "user-a", ["Requester"], ["finance"])
    response = client.post(
        "/requests",
        data={"department": "finance", "description": "Paper", "amount": "10"},
        base_url=HTTPS,
    )
    assert response.status_code == 400
    db.close_pool()


def test_logout_requires_post(client):
    assert client.get("/logout", base_url=HTTPS).status_code == 405


def test_errors_do_not_leak_details(client):
    # The database is unreachable in this test: the handler must not say so.
    sign_in(client, "user-a", ["Requester"], ["finance"])
    response = client.get("/", base_url=HTTPS)
    assert response.status_code == 500
    assert response.get_json() == {"error": "Internal Server Error"}


def test_health_reports_database_failure(client):
    assert client.get("/healthz", base_url=HTTPS).status_code == 503


def test_roles_and_departments_come_from_token_claims():
    user = user_from_claims(
        {"sub": "abc", "name": "A. Example", "roles": ["Approver", "Dept.Finance", "Dept.Quality"]}
    )
    assert user["roles"] == ["Approver"]
    assert user["departments"] == ["finance", "quality"]


def test_user_without_roles_gets_none():
    user = user_from_claims({"sub": "abc"})
    assert user["roles"] == []
    assert user["departments"] == []
