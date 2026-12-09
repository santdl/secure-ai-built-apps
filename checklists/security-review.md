# Security review checklist

For the manual review step of the
[workflow](../docs/03-review-and-release-workflow.md). Items are marked with
the lowest risk tier at which they apply: a Tier 1 review covers T1 items, a
Tier 2 review covers T1 and T2, a Tier 3 review covers everything.

Record each item as Pass, Fail (with a finding and severity) or Not
applicable (with the reason) in the
[review report](../templates/review-report.md). "I asked the AI assistant and
it said yes" is not evidence. Evidence is a test, a request you made
yourself, or a line of code you read.

## Authentication and session

| ID | Tier | Check | How to verify |
|---|---|---|---|
| SEC-01 | T1 | Sign-in is delegated to the corporate identity provider through OIDC. There is no local password table, no home-made login form and no "temporary" bypass. | Search the code for password handling and for routes that set a session without the identity provider. |
| SEC-02 | T1 | The ID token is validated with a maintained library: signature, issuer, audience, expiry, nonce. The application is registered as single-tenant unless multi-tenant is in the spec. | Read the callback handler. Confirm no manual JWT decoding with verification disabled. |
| SEC-03 | T1 | Every route requires an authenticated session except an explicit, short allowlist (health check, sign-in, callback, static assets). | List all routes. Request each one without a session cookie. |
| SEC-04 | T1 | Session cookies are `Secure`, `HttpOnly` and `SameSite=Lax` or stricter. The session expires after inactivity and on sign-out. The signing key is a long random secret from the environment. | Inspect the cookie in the browser. Read the configuration. |
| SEC-05 | T2 | State-changing requests are protected against cross-site request forgery. No state changes on GET. | Submit a form without the token. Search for GET routes that write. |

## Authorization

| ID | Tier | Check | How to verify |
|---|---|---|---|
| SEC-06 | T1 | Every route states the role it requires, enforced on the server. Hiding a button is not access control. | Sign in as a low-privilege user and call privileged URLs directly. |
| SEC-07 | T1 | Object-level access: a user cannot read or change another user's or department's record by changing an identifier in the URL, the form or the JSON body. | With two users of different scope, swap identifiers. |
| SEC-08 | T2 | Roles come from the identity provider (groups or app roles), not from a field the user can edit or a list hard-coded in the application. | Read where roles are loaded. |
| SEC-09 | T2 | Where users see only part of the data, row-level security is enabled and forced in the database, and the runtime role cannot bypass it. | Connect with the runtime role, set a different scope, query. |
| SEC-10 | T2 | Administrative functions (user management, configuration, exports of everything) are separate, require a distinct role and are logged. | List admin routes, test as a non-admin. |
| SEC-11 | T3 | Approval flows enforce separation of duties: a user cannot approve their own request, and approval levels cannot be skipped by calling the endpoint directly. | Attempt both. |
| SEC-12 | T2 | Business rules are enforced on the server: totals, limits, statuses and prices are recalculated or validated, not trusted from the browser. | Tamper with a request in the browser's developer tools. |

## Input, output and data access

| ID | Tier | Check | How to verify |
|---|---|---|---|
| SEC-13 | T1 | All SQL uses parameterized queries or an ORM. No query is built with string formatting or concatenation from request data. | Search for f-strings, `%` formatting and `+` near SQL. |
| SEC-14 | T1 | HTML output is escaped by the template engine. No use of `\|safe`, `Markup()` or `innerHTML` with user-controlled content. | Search for those constructs. Enter `<script>` in every text field. |
| SEC-15 | T2 | The application does not implement its own cryptography, and does not use MD5, SHA-1 or unsalted hashes for anything security-relevant. Random tokens come from a cryptographic source. | Search for `hashlib`, `random`. |
| SEC-16 | T2 | No user input reaches a shell command, `eval`, `exec`, a template string, a deserializer (`pickle`, unsafe YAML load) or an outbound URL without strict validation. | Search for those calls. |
| SEC-17 | T2 | File uploads: size limit, allowlist of types checked by content, stored outside the web root under a generated name, never executed, served with a safe content type. | Upload an oversized file, a renamed executable, a file named `../../x`. |

## Configuration and exposure

| ID | Tier | Check | How to verify |
|---|---|---|---|
| SEC-18 | T1 | No secret in the repository, its history, the image or the client-side code. | Secret scan over full history. Inspect the built image and the browser's network tab. |
| SEC-19 | T1 | Debug mode is off in production. Error pages show no stack trace, query or configuration. The application fails to start if a required secret is missing, instead of falling back to a default. | Trigger an error in staging. Read the configuration loader. |
| SEC-20 | T1 | Security headers are set: `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `Content-Security-Policy` (at least `frame-ancestors` and a restrictive `default-src`), `Referrer-Policy`. | Inspect response headers. |
| SEC-21 | T2 | CORS is not enabled, or is restricted to named origins. Never `*` together with credentials. | Read the configuration. |
| SEC-22 | T2 | No leftover endpoints: debug routes, test pages, database consoles, API documentation with "try it" enabled, sample users, seed scripts that run in production. | Compare the route list to the spec. |
| SEC-23 | T1 | The container runs as non-root, exposes one port, has no development tools or package caches, and the application port is not published on the host. | Read the Dockerfile and the service definition. Port scan from outside. |

## Data protection

| ID | Tier | Check | How to verify |
|---|---|---|---|
| SEC-24 | T2 | The application stores only the data in its spec. Personal data has a stated purpose, a retention period and a deletion path. | Compare the schema to the spec. |
| SEC-25 | T3 | Restricted data is not written to logs, URLs, caches, browser storage, error messages or analytics, and is not sent to external services (including AI services) beyond what the spec approves. | Search the code for outbound calls. Read sample logs. |

## Logging and errors

| ID | Tier | Check | How to verify |
|---|---|---|---|
| SEC-26 | T1 | Security events are logged with user, action, object, time and source address: sign-in, sign-out, access denied, create, update, delete, approve, export. | Perform each action in staging and read the log. |
| SEC-27 | T1 | Logs contain no passwords, tokens, session identifiers, connection strings or full personal records. | Search the log output of a test session. |
| SEC-28 | T2 | Errors fail closed: an exception in an authorization check denies access, a failed transaction rolls back completely, timeouts are set on every outbound call, and exceptions are not silently swallowed. | Read exception handlers. Search for bare `except:` and `pass`. |

## Dependencies and build

| ID | Tier | Check | How to verify |
|---|---|---|---|
| SEC-29 | T1 | Every dependency exists in the official registry, is the intended package (no look-alike names), and is actively maintained. | Check each direct dependency by hand once. |
| SEC-30 | T1 | Dependencies are pinned to exact versions and the audit reports no known vulnerability rated High or Critical. | Read the lock file. Run the audit. |
| SEC-31 | T2 | The base image is an official image on a supported version. CI actions are pinned to a commit SHA. No build step downloads and executes a script from the internet without verifying its checksum. | Read the Dockerfile and the workflow. |
| SEC-32 | T2 | Unused dependencies and unused code have been removed. | Compare imports to the dependency list. |

## Applications that call AI models at runtime

Apply in addition, for any application that sends data to a language model
or lets a model call tools.

| ID | Tier | Check | How to verify |
|---|---|---|---|
| SEC-33 | T2 | Model output is treated as untrusted input: escaped before display, validated before it is used in a query, a command or an action. | Trace where model output flows. |
| SEC-34 | T2 | The model receives only data the current user is authorized to see. Retrieval applies the same access rules as the rest of the application. | Ask the feature, as a low-privilege user, about another department's data. |
| SEC-35 | T2 | Tools available to the model are the minimum needed, with narrow permissions. Actions that change data or send messages require confirmation by the user or are reversible, and are logged. | List the tools and their credentials. |
| SEC-36 | T2 | Text from documents, emails, web pages or database fields that is placed in a prompt cannot override the system's instructions in a way that leaks data or triggers actions. | Plant an instruction in a document and observe. |
| SEC-37 | T2 | The AI service is approved for the classification of the data sent to it, usage has a spending limit, and prompts containing Restricted data are not logged in full. | Check the contract terms and the provider settings. |
