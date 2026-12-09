"""Authorization tests against a real PostgreSQL with row-level security.

One test per rule about who may do what, proving that others cannot
(STD-14). These are the tests that keep a later AI-assisted change from
silently removing an access rule.
"""

from __future__ import annotations

import psycopg
import pytest

from .conftest import sign_in

HTTPS = "https://localhost"
pytestmark = pytest.mark.usefixtures("clean_table")


def _create(client, department="finance", amount="150.00", description="Label printer"):
    return client.post(
        "/requests",
        data={"department": department, "description": description, "amount": amount},
        base_url=HTTPS,
    )


def test_requester_creates_and_sees_own_department(client, database):
    sign_in(client, "ana", ["Requester"], ["finance"])
    assert _create(client).status_code == 201
    page = client.get("/", base_url=HTTPS)
    assert page.status_code == 200
    assert b"Label printer" in page.data


def test_other_department_cannot_see_the_request(app, client, database):
    sign_in(client, "ana", ["Requester"], ["finance"])
    _create(client)
    other = app.test_client()
    sign_in(other, "bruno", ["Requester"], ["production"])
    assert b"Label printer" not in other.get("/", base_url=HTTPS).data


def test_user_with_no_department_sees_nothing(app, client, database):
    sign_in(client, "ana", ["Requester"], ["finance"])
    _create(client)
    nobody = app.test_client()
    sign_in(nobody, "carla", ["Requester"], [])
    assert b"Label printer" not in nobody.get("/", base_url=HTTPS).data


def test_cannot_create_for_a_department_one_does_not_belong_to(client, database):
    sign_in(client, "ana", ["Requester"], ["finance"])
    assert _create(client, department="production").status_code == 403


@pytest.mark.parametrize("amount", ["0", "-5", "abc", "NaN", "1e12", ""])
def test_invalid_amounts_are_rejected(client, database, amount):
    sign_in(client, "ana", ["Requester"], ["finance"])
    assert _create(client, amount=amount).status_code == 400


def test_script_in_description_is_escaped(client, database):
    sign_in(client, "ana", ["Requester"], ["finance"])
    _create(client, description="<script>alert(1)</script>")
    page = client.get("/", base_url=HTTPS).data
    assert b"<script>alert(1)</script>" not in page
    assert b"&lt;script&gt;" in page


def test_approver_of_same_department_can_approve(app, client, database):
    sign_in(client, "ana", ["Requester"], ["finance"])
    request_id = _create(client).get_json()["id"]
    approver = app.test_client()
    sign_in(approver, "diego", ["Approver"], ["finance"])
    response = approver.post(f"/requests/{request_id}/approve", base_url=HTTPS)
    assert response.status_code == 200


def test_approver_of_other_department_cannot_approve(app, client, database):
    sign_in(client, "ana", ["Requester"], ["finance"])
    request_id = _create(client).get_json()["id"]
    approver = app.test_client()
    sign_in(approver, "elisa", ["Approver"], ["production"])
    response = approver.post(f"/requests/{request_id}/approve", base_url=HTTPS)
    assert response.status_code == 404


def test_nobody_approves_their_own_request(client, database):
    sign_in(client, "ana", ["Requester", "Approver"], ["finance"])
    request_id = _create(client).get_json()["id"]
    response = client.post(f"/requests/{request_id}/approve", base_url=HTTPS)
    assert response.status_code == 404


def test_a_request_is_approved_only_once(app, client, database):
    sign_in(client, "ana", ["Requester"], ["finance"])
    request_id = _create(client).get_json()["id"]
    approver = app.test_client()
    sign_in(approver, "diego", ["Approver"], ["finance"])
    assert approver.post(f"/requests/{request_id}/approve", base_url=HTTPS).status_code == 200
    assert approver.post(f"/requests/{request_id}/approve", base_url=HTTPS).status_code == 404


def test_runtime_role_sees_nothing_without_a_user_scope(client, database):
    """The policy fails closed: a query outside user_transaction returns no rows."""
    sign_in(client, "ana", ["Requester"], ["finance"])
    _create(client)
    with psycopg.connect(database) as conn:
        assert conn.execute("SELECT count(*) FROM purchase_request").fetchone()[0] == 0


def test_runtime_role_cannot_delete_or_change_the_schema(database):
    with psycopg.connect(database) as conn:
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("DELETE FROM purchase_request")
        conn.rollback()
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("ALTER TABLE purchase_request DISABLE ROW LEVEL SECURITY")
        conn.rollback()
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("DROP POLICY department_isolation ON purchase_request")


def test_scope_does_not_leak_between_pooled_connections(app, client, database):
    """Transaction-local settings must not survive into the next request."""
    sign_in(client, "ana", ["Requester"], ["finance"])
    _create(client)
    for _ in range(10):
        nobody = app.test_client()
        sign_in(nobody, "carla", ["Requester"], [])
        assert b"Label printer" not in nobody.get("/", base_url=HTTPS).data
