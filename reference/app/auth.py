"""Sign-in through the corporate identity provider (ENV-01 to ENV-03).

OpenID Connect authorization code flow with PKCE, using Authlib. The library
validates the ID token (signature, issuer, audience, expiry, nonce). This
application stores no passwords and implements no login form (SEC-01, SEC-02).

Roles come from the ``roles`` claim of the ID token (SEC-08). In Microsoft
Entra ID these are app roles assigned to users or groups on the enterprise
application. Two kinds are used here:

- functional roles, for example ``Requester`` and ``Approver``
- scope roles prefixed with ``Dept.``, for example ``Dept.Finance``, which
  become the user's departments for row-level security
"""

from __future__ import annotations

import time
from collections.abc import Callable
from functools import wraps

from authlib.integrations.flask_client import OAuth
from flask import (
    Blueprint,
    abort,
    current_app,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from .audit import audit_event

DEPARTMENT_PREFIX = "Dept."

oauth = OAuth()
bp = Blueprint("auth", __name__)


def init_oauth(app) -> None:
    settings = app.config["SETTINGS"]
    oauth.init_app(app)
    oauth.register(
        name="oidc",
        client_id=settings.oidc_client_id,
        client_secret=settings.oidc_client_secret,
        server_metadata_url=f"{settings.oidc_issuer}/.well-known/openid-configuration",
        client_kwargs={"scope": "openid profile email", "code_challenge_method": "S256"},
        overwrite=True,
    )


def user_from_claims(claims: dict) -> dict:
    """Reduce ID token claims to what the session needs. Keep it small."""
    roles = claims.get("roles") or []
    if isinstance(roles, str):
        roles = [roles]
    return {
        "sub": claims["sub"],
        "name": claims.get("name") or claims.get("preferred_username") or claims["sub"],
        "roles": sorted(r for r in roles if not r.startswith(DEPARTMENT_PREFIX)),
        "departments": sorted(
            r[len(DEPARTMENT_PREFIX) :].lower() for r in roles if r.startswith(DEPARTMENT_PREFIX)
        ),
    }


def current_user() -> dict | None:
    """Return the signed-in user, or None when the session is absent or idle too long."""
    user = session.get("user")
    if not user:
        return None
    idle_limit = current_app.config["SETTINGS"].idle_timeout.total_seconds()
    now = time.time()
    if now - session.get("last_seen", 0) > idle_limit:
        session.clear()
        return None
    session["last_seen"] = now
    return user


def login_required(view: Callable) -> Callable:
    @wraps(view)
    def wrapper(*args, **kwargs):
        if current_user() is None:
            if request.method == "GET" and not request.path.startswith("/api/"):
                return redirect(url_for("auth.login"))
            abort(401)
        return view(*args, **kwargs)

    return wrapper


def roles_required(*required: str) -> Callable:
    """Allow the request only when the user holds at least one of ``required``."""

    def decorator(view: Callable) -> Callable:
        @wraps(view)
        @login_required
        def wrapper(*args, **kwargs):
            user = session["user"]
            if not set(required) & set(user["roles"]):
                audit_event("access_denied", outcome="denied", required_roles=list(required))
                abort(403)
            return view(*args, **kwargs)

        return wrapper

    return decorator


@bp.get("/login")
def login():
    redirect_uri = url_for("auth.callback", _external=True)
    return oauth.oidc.authorize_redirect(redirect_uri)


@bp.get("/auth/callback")
def callback():
    token = oauth.oidc.authorize_access_token()
    claims = token.get("userinfo")
    if not claims or "sub" not in claims:
        audit_event("sign_in", outcome="failure", reason="no_id_token_claims")
        abort(401)
    # Start from an empty session so a pre-login session cannot be reused.
    session.clear()
    session.permanent = True
    session["user"] = user_from_claims(claims)
    session["last_seen"] = time.time()
    audit_event("sign_in")
    return redirect(url_for("main.index"))


@bp.post("/logout")
def logout():
    if session.get("user"):
        audit_event("sign_out")
    session.clear()
    return render_template("signed_out.html")
