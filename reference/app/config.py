"""Configuration loaded from environment variables only (ENV-19, STD-08).

The application refuses to start when a required value is missing. There are
no default secrets (SEC-19).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import timedelta

REQUIRED = (
    "SECRET_KEY",
    "DATABASE_URL",
    "OIDC_ISSUER",
    "OIDC_CLIENT_ID",
    "OIDC_CLIENT_SECRET",
)

MIN_SECRET_KEY_LENGTH = 32


class ConfigError(RuntimeError):
    """Raised at startup when the environment is incomplete or unsafe."""


@dataclass(frozen=True)
class Settings:
    secret_key: str
    database_url: str
    oidc_issuer: str
    oidc_client_id: str
    oidc_client_secret: str
    idle_timeout: timedelta
    session_lifetime: timedelta
    db_pool_max: int
    db_pool_timeout: float


def load_settings(env: dict[str, str] | None = None) -> Settings:
    env = dict(os.environ if env is None else env)

    missing = [name for name in REQUIRED if not env.get(name)]
    if missing:
        raise ConfigError("Missing required environment variables: " + ", ".join(missing))

    if len(env["SECRET_KEY"]) < MIN_SECRET_KEY_LENGTH:
        raise ConfigError(f"SECRET_KEY must be at least {MIN_SECRET_KEY_LENGTH} characters")

    if not env["OIDC_ISSUER"].startswith("https://"):
        raise ConfigError("OIDC_ISSUER must be an https URL")

    return Settings(
        secret_key=env["SECRET_KEY"],
        database_url=env["DATABASE_URL"],
        oidc_issuer=env["OIDC_ISSUER"].rstrip("/"),
        oidc_client_id=env["OIDC_CLIENT_ID"],
        oidc_client_secret=env["OIDC_CLIENT_SECRET"],
        idle_timeout=timedelta(minutes=int(env.get("SESSION_IDLE_MINUTES", "30"))),
        session_lifetime=timedelta(hours=int(env.get("SESSION_MAX_HOURS", "8"))),
        db_pool_max=int(env.get("DB_POOL_MAX", "5")),
        db_pool_timeout=float(env.get("DB_POOL_TIMEOUT_SECONDS", "5")),
    )
