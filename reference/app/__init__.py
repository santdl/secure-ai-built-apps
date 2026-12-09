"""Reference application for the Secure AI-Built Apps environment standard."""

from __future__ import annotations

from flask import Flask, jsonify
from flask_wtf.csrf import CSRFProtect
from werkzeug.exceptions import HTTPException
from werkzeug.middleware.proxy_fix import ProxyFix

from . import auth, db, routes
from .audit import configure_logging
from .config import Settings, load_settings

csrf = CSRFProtect()

SECURITY_HEADERS = {
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": (
        "default-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    ),
    "Permissions-Policy": "camera=(), geolocation=(), microphone=()",
    "Cross-Origin-Opener-Policy": "same-origin",
}


def create_app(settings: Settings | None = None) -> Flask:
    settings = settings or load_settings()
    configure_logging()

    app = Flask(__name__)
    app.config.update(
        SETTINGS=settings,
        SECRET_KEY=settings.secret_key,
        SESSION_COOKIE_NAME="__Host-session",
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=settings.session_lifetime,
        MAX_CONTENT_LENGTH=1 * 1024 * 1024,
        WTF_CSRF_TIME_LIMIT=None,  # token lives as long as the session
    )

    # Trust exactly one reverse proxy hop for client address, scheme and host.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    csrf.init_app(app)
    db.init_pool(settings.database_url, settings.db_pool_max, settings.db_pool_timeout)
    auth.init_oauth(app)

    app.register_blueprint(auth.bp)
    app.register_blueprint(routes.bp)

    @app.after_request
    def set_security_headers(response):
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        # Responses may contain per-user data. Keep them out of shared caches.
        response.headers.setdefault("Cache-Control", "no-store")
        return response

    @app.errorhandler(HTTPException)
    def http_error(error: HTTPException):
        return jsonify(error=error.name), error.code

    @app.errorhandler(Exception)
    def unexpected_error(error: Exception):
        # Log the detail, return none of it (SEC-19).
        app.logger.exception("unhandled_exception")
        return jsonify(error="Internal Server Error"), 500

    return app
