"""Structured logging and audit events (ENV-28, SEC-26, SEC-27).

One JSON object per line on standard output. The hosting platform collects
it. Never pass secrets, tokens or full personal records to these functions.
"""

from __future__ import annotations

import json
import logging
import sys
from datetime import UTC, datetime

from flask import has_request_context, request, session

_audit = logging.getLogger("audit")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "time": datetime.now(UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        payload.update(getattr(record, "fields", {}))
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


def configure_logging() -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(logging.INFO)


def audit_event(action: str, *, outcome: str = "success", **details: object) -> None:
    """Record a security-relevant event: who, what, when, from where."""
    fields: dict[str, object] = {"event": "audit", "action": action, "outcome": outcome}
    if has_request_context():
        user = session.get("user") or {}
        fields.update(
            user=user.get("sub"),
            source_ip=request.remote_addr,
            method=request.method,
            path=request.path,
        )
    fields.update(details)
    _audit.info(action, extra={"fields": fields})
