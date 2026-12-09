-- Schema for the reference application.
-- Run as the migration role (the owner of the schema), never as the runtime
-- role. The runtime role receives only the privileges granted at the end.
--
-- Row-level security pattern (ENV-04, SEC-09):
--   * the application sets app.user_id and app.departments per transaction
--   * policies compare each row's department with app.departments
--   * with no setting, current_setting(..., true) returns NULL, the
--     comparison is NULL, and no row is visible: the policy fails closed
--   * FORCE makes the policy apply to the table owner as well

BEGIN;

CREATE TABLE purchase_request (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    department  text NOT NULL CHECK (department = lower(department)),
    requester   text NOT NULL,
    description text NOT NULL CHECK (char_length(description) BETWEEN 3 AND 500),
    amount      numeric(12, 2) NOT NULL CHECK (amount > 0),
    status      text NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending', 'approved', 'rejected')),
    approved_by text,
    created_at  timestamptz NOT NULL DEFAULT now(),
    decided_at  timestamptz,
    -- Separation of duties is enforced in the database as well as in the
    -- application (SEC-11).
    CONSTRAINT approver_is_not_requester
        CHECK (approved_by IS NULL OR approved_by <> requester)
);

CREATE INDEX purchase_request_department_created_idx
    ON purchase_request (department, created_at DESC);

ALTER TABLE purchase_request ENABLE ROW LEVEL SECURITY;
ALTER TABLE purchase_request FORCE ROW LEVEL SECURITY;

CREATE POLICY department_isolation ON purchase_request
    USING (
        department = ANY (string_to_array(current_setting('app.departments', true), ','))
    )
    WITH CHECK (
        department = ANY (string_to_array(current_setting('app.departments', true), ','))
    );

-- Least privilege for the runtime role (ENV-16): no DELETE, no TRUNCATE, no
-- DDL. Records are decided, not removed.
GRANT SELECT, INSERT, UPDATE ON purchase_request TO app_runtime;

COMMIT;
