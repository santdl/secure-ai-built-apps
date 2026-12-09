# Reference application

A deliberately small web application that passes the
[checklists](../checklists/). Use it as the starting point for a new
application, or as the "what good looks like" when reviewing one.

The feature is trivial on purpose: purchase requests that users see by
department and that an approver can approve. What matters is the plumbing
around it.

| Pattern | Where | Checklist |
|---|---|---|
| Configuration from the environment only; refuses to start without secrets | `app/config.py` | SEC-18, SEC-19 |
| Sign-in through the identity provider (OIDC code flow with PKCE) | `app/auth.py` | SEC-01, SEC-02 |
| Deny by default: `login_required` and `roles_required` on every route | `app/auth.py`, `app/routes.py` | SEC-03, SEC-06 |
| Roles and data scope from identity provider claims | `app/auth.py` | SEC-08 |
| Session cookie flags, idle timeout, fresh session at sign-in | `app/__init__.py`, `app/auth.py` | SEC-04 |
| CSRF protection on every state change | `app/__init__.py` | SEC-05 |
| Row-level security with transaction-local user scope | `app/db.py`, `db/001_schema.sql` | SEC-07, SEC-09 |
| Least-privilege runtime database role | `db/init/10-roles.sh`, `db/001_schema.sql` | ENV-16 |
| Separation of duties in the application and in the database | `app/routes.py`, `db/001_schema.sql` | SEC-11 |
| Server-side validation and parameterized SQL | `app/routes.py` | SEC-12, SEC-13 |
| Security headers | `app/__init__.py` | SEC-20 |
| Structured audit log | `app/audit.py` | SEC-26, SEC-27 |
| Errors without details; fail closed | `app/__init__.py` | SEC-19, SEC-28 |
| Non-root, read-only, capability-free container | `Dockerfile`, `compose.yaml` | SEC-23, ENV-12 |
| Dependencies pinned with hashes | `requirements.txt` | SEC-30, ENV-25 |
| One test per access rule | `tests/test_access_control.py` | STD-14 |
| Encrypted off-site backup and restore test | `ops/` | ENV-31 |

## Run the tests

```bash
cd reference
python -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.txt
pip install --require-hashes -r requirements-dev.txt

ruff check . && ruff format --check .
pytest                      # tests that need no database
```

The access control tests need PostgreSQL. Point them at an empty, disposable
database with an administrative role:

```bash
docker run --rm -d --name ref-test-db -p 127.0.0.1:5432:5432 \
  -e POSTGRES_PASSWORD=local-test-only postgres:17
TEST_DATABASE_ADMIN_URL=postgresql://postgres:local-test-only@127.0.0.1:5432/postgres pytest
docker stop ref-test-db
```

## Run locally

1. Register an application in your identity provider with the redirect
   address `http://localhost:8000/auth/callback`, and define the app roles
   `Requester`, `Approver` and at least one `Dept.<name>` role. Assign them
   to a test user.
2. `cp .env.example .env` and fill in every value.
3. `docker compose up --build`
4. Open <http://localhost:8000>.

The session cookie is marked `Secure` and uses the `__Host-` prefix, so
browsers accept it only over HTTPS, with an exception most browsers make for
`localhost`. In staging and production the application must sit behind the
TLS-terminating reverse proxy.

## Microsoft Entra ID notes

- Register the application as single-tenant. Issuer:
  `https://login.microsoftonline.com/<tenant-id>/v2.0`.
- Create the app roles on the app registration and assign users or groups to
  them on the enterprise application. Enable "Assignment required" so that
  only assigned users can sign in.
- Roles arrive in the `roles` claim of the ID token.

## What has and has not been verified

Verified at release 0.1.0: lint, formatting, static analysis, dependency
audit, the full test suite against PostgreSQL 16, the container build, and
the container starting and reporting healthy as a non-root user on a
read-only filesystem with all capabilities dropped.

Not verified by the automated tests: the interactive sign-in round trip
against a live identity provider (the tests place a user in the session, as
the callback would), and the backup scripts against a real off-site
destination. Test both in your own staging environment before relying on
them.

## Regenerating the lock files

```bash
uv pip compile --generate-hashes --python-version 3.13 requirements.in -o requirements.txt
uv pip compile --generate-hashes --python-version 3.13 requirements-dev.in -o requirements-dev.txt
```
