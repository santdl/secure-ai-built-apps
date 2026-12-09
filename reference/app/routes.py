"""Example feature: purchase requests visible by department, with approval.

Small on purpose. It exists to show the patterns the checklists look for:
role checks on every route (SEC-06), object-level access through row-level
security (SEC-07, SEC-09), server-side validation (SEC-12), separation of
duties (SEC-11), parameterized SQL (SEC-13) and audit events (SEC-26).
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from flask import Blueprint, abort, jsonify, render_template, request, session

from . import db
from .audit import audit_event
from .auth import login_required, roles_required

bp = Blueprint("main", __name__)

MAX_AMOUNT = Decimal("1000000")
PAGE_SIZE = 50


@bp.get("/healthz")
def healthz():
    """Unauthenticated health check for the platform and monitoring (ENV-30)."""
    if db.is_healthy():
        return jsonify(status="ok")
    return jsonify(status="unavailable"), 503


@bp.get("/")
@login_required
def index():
    user = session["user"]
    with db.user_transaction(user) as conn:
        rows = conn.execute(
            "SELECT id, department, requester, description, amount, status "
            "FROM purchase_request ORDER BY created_at DESC LIMIT %s",
            (PAGE_SIZE,),
        ).fetchall()
    return render_template("index.html", user=user, requests=rows)


@bp.post("/requests")
@roles_required("Requester")
def create_request():
    user = session["user"]
    department = (request.form.get("department") or "").strip().lower()
    description = (request.form.get("description") or "").strip()

    try:
        amount = Decimal(request.form.get("amount") or "")
    except InvalidOperation:
        abort(400)
    if not amount.is_finite() or amount <= 0 or amount > MAX_AMOUNT:
        abort(400)
    if not 3 <= len(description) <= 500:
        abort(400)
    if department not in user["departments"]:
        audit_event("request_create", outcome="denied", department=department)
        abort(403)

    with db.user_transaction(user) as conn:
        row = conn.execute(
            "INSERT INTO purchase_request (department, requester, description, amount) "
            "VALUES (%s, %s, %s, %s) RETURNING id",
            (department, user["sub"], description, amount),
        ).fetchone()

    audit_event("request_create", request_id=row["id"], department=department)
    return jsonify(id=row["id"]), 201


@bp.post("/requests/<int:request_id>/approve")
@roles_required("Approver")
def approve_request(request_id: int):
    user = session["user"]
    with db.user_transaction(user) as conn:
        row = conn.execute(
            "UPDATE purchase_request "
            "SET status = 'approved', approved_by = %s, decided_at = now() "
            "WHERE id = %s AND status = 'pending' AND requester <> %s "
            "RETURNING id",
            (user["sub"], request_id, user["sub"]),
        ).fetchone()

    if row is None:
        # Not found, not in the user's departments, already decided, or the
        # user's own request. The response does not say which.
        audit_event("request_approve", outcome="denied", request_id=request_id)
        abort(404)

    audit_event("request_approve", request_id=request_id)
    return jsonify(id=request_id, status="approved")
