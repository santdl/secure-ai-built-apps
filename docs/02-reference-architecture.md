# 2. Reference architecture

One way to satisfy the [environment standard](01-environment-standard.md) at a
cost and complexity an SMB can sustain. It is deliberately boring: a single
server per environment, containers, one reverse proxy, one database engine,
the identity provider the company already has.

## 2.1 Overview

```mermaid
flowchart LR
    user([Employee browser])
    idp[(Corporate identity provider<br/>OIDC, MFA)]
    gh[Code hosting<br/>protected branch, CI]
    reg[(Container registry)]

    subgraph host[Server: hardened Linux, host firewall]
        proxy[Reverse proxy<br/>TLS, HSTS, rate limits]
        subgraph net_app[Private network per application]
            app[Application container<br/>non-root, read-only filesystem]
            db[(PostgreSQL<br/>row-level security)]
        end
        mon[Monitoring]
        bkp[Backup job]
    end

    erp[(ERP / system of record)]
    offsite[(Off-site encrypted backups)]

    user -- HTTPS 443 --> proxy
    user -. sign-in .-> idp
    proxy --> app
    app -- OIDC code flow --> idp
    app --> db
    app -- read-only service account --> erp
    gh -- image --> reg
    reg -- approved deploy --> app
    bkp --> db
    bkp -- encrypted --> offsite
    mon -. health checks .-> app
```

## 2.2 Components

| Component | Reference choice | What the standard requires of it |
|---|---|---|
| Identity provider | Microsoft Entra ID | OIDC, MFA, groups or app roles (ENV-01 to ENV-03) |
| Host | One Linux VPS per environment (production, staging) | Supported OS, automatic security updates, SSH keys only (ENV-05, ENV-11, ENV-14) |
| Container platform | Docker with a self-hosted management panel (for example Easypanel or Coolify) | Non-root containers, limits, no published internal ports (ENV-07, ENV-08, ENV-12) |
| Reverse proxy | Traefik (bundled with the panel) | TLS with automatic certificates, HTTPS redirect, HSTS (ENV-09) |
| Application runtime | Python, Flask, Gunicorn | See the [reference application](../reference/) |
| Database | PostgreSQL, one database and role per application | Least-privilege runtime role, row-level security (ENV-04, ENV-16) |
| Code hosting and CI | GitHub organization, GitHub Actions | Protected branch, required checks, pinned actions (ENV-23 to ENV-27) |
| Monitoring | Uptime Kuma or equivalent | Health, certificate expiry, backup success (ENV-30) |
| Backups | `pg_dump`, encrypted, copied off-site | Daily, tested restore (ENV-31) |

The management panel is a convenience, not a security boundary. It holds
credentials for every application it deploys, so it is treated as the most
sensitive system in the environment: MFA, not reachable from the public
internet (ENV-08), updated promptly.

## 2.3 Trust boundaries

1. **Internet to reverse proxy.** The only public entry point. Everything
   arriving here is untrusted, including requests from signed-in employees.
2. **Reverse proxy to application.** The application trusts the proxy for the
   client address and scheme (`X-Forwarded-*`) and nothing else. It trusts
   exactly one proxy hop.
3. **Application to database.** The application connects with a runtime role
   that can read and write only its own tables and is subject to row-level
   security. The application tells the database who the user is for each
   transaction; the database decides which rows that user may see.
4. **Application to system of record.** A dedicated, read-only service account
   by default. Writing to the ERP is a Tier 3 capability that must appear in
   the approved spec.
5. **Pipeline to production.** The pipeline is the only path to production.
   Its credentials are scoped to deployment and stored as protected
   environment secrets that require an approval to use.
6. **AI assistant to codebase.** The assistant is an untrusted contributor. It
   never receives production credentials or production data, and everything
   it writes goes through the same pull request and review as human-written
   code ([governance, section 5](04-governance.md#5-rules-for-ai-coding-assistants)).

## 2.4 Request flow

1. The browser requests the application over HTTPS. The proxy terminates TLS
   and forwards the request on the application's private network.
2. With no session, the application redirects to the identity provider
   (authorization code flow with PKCE). The identity provider authenticates
   the user and enforces MFA.
3. On return, the application validates the ID token (signature, issuer,
   audience, expiry, nonce), reads the user's identifier and application
   roles, and creates a server-signed session cookie marked `Secure`,
   `HttpOnly` and `SameSite=Lax`.
4. For each request, the application checks the session and the role required
   by the route before doing any work.
5. For each database transaction, the application sets the user's identity
   and scope as transaction-local settings. Row-level security policies use
   those settings to filter rows. A query that forgets a `WHERE` clause still
   returns only the rows the user is entitled to.
6. The application writes a structured audit log entry for security-relevant
   events.

## 2.5 Delivery flow

1. The author works on a branch, with the AI assistant operating under the
   project's [instructions file](../templates/AGENTS.md).
2. A pull request triggers CI: lint, tests, static analysis, dependency audit,
   secret scan, container build.
3. The reviewer completes the checklists for the application's risk tier and
   records the result in a [review report](../templates/review-report.md).
4. Merge to the default branch deploys to staging automatically.
5. The author validates the application in staging against the acceptance
   criteria in the spec.
6. A production deployment is requested, approved by the reviewer through the
   protected environment, and executed by the pipeline.
7. The inventory is updated with the release, the report and the next review
   date.

## 2.6 Known limits of this architecture

Stated plainly so that nobody mistakes the baseline for more than it is:

- **A single server is a single point of failure.** Availability depends on
  backups and on how quickly the environment can be rebuilt. This is
  acceptable for internal tools with a recovery time objective measured in
  hours. It is not acceptable for anything customers or production lines
  depend on minute to minute.
- **Container isolation is not virtual machine isolation.** All applications
  on a host share a kernel. Applications of different sensitivity that must be
  strongly isolated belong on separate hosts.
- **No web application firewall and no intrusion detection are included.** The
  baseline relies on reducing exposure (ENV-08, ENV-13), strong
  authentication and patching.
- **Regulated workloads need more.** Systems that hold US federal contract
  information, controlled unclassified information, protected health
  information or electronic quality records subject to FDA regulation carry
  specific obligations that this baseline does not by itself satisfy.
