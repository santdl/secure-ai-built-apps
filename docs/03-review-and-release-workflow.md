# 3. Review and release workflow

How an application built by a business user with an AI assistant gets from a
working prototype to production, and what happens to it afterwards.

```mermaid
flowchart LR
    A[1 Intake] --> B[2 Risk tier]
    B --> C[3 Automated checks]
    C --> D[4 Manual review]
    D --> E[5 Remediation]
    E --> C
    D --> F[6 Staging validation]
    F --> G[7 Release approval]
    G --> H[8 Operate and re-review]
    H --> I[9 Retire]
```

## 1. Intake

The author submits the application with the
[intake checklist](../checklists/intake.md) and a short
[spec](../templates/app-spec.md): what the application is for, who uses it,
what data it reads and writes, and what it connects to.

Intake has one purpose: to make sure the reviewer knows what the application
is supposed to do before reading what it actually does. AI-generated code
frequently does more than was asked (extra endpoints, debug routes, an admin
page nobody requested). Without a spec there is nothing to compare it to.

An application that is already in use without review is handled the same way,
with one addition: it is entered in the inventory immediately with status
`unreviewed`, and if it exposes sensitive data to the internet it is taken
offline before the review, not after.

## 2. Risk tiers

The tier is assigned at intake by the reviewer and decides the depth of
review. When in doubt, the higher tier applies.

| | Tier 1 | Tier 2 | Tier 3 |
|---|---|---|---|
| Data | Public or internal, non-sensitive | Confidential business data | Personal data, regulated records, credentials, financial approvals |
| Systems of record | None | Reads from ERP, CRM or similar | Writes to a system of record |
| Exposure | Internal network only | Internet-reachable behind SSO | Internet-reachable behind SSO, or used by external parties |
| Failure impact | Inconvenience | A department loses a working tool for a day | Wrong decisions, financial loss, legal or regulatory exposure |
| Automated checks | All | All | All |
| Security checklist | Items marked T1 | Items marked T1 and T2 | All items |
| Performance checklist | Not required | Required | Required, with a load test |
| Threat model | Not required | Short, in the spec | Written, reviewed |
| Second reviewer | No | No | Yes, for authorization and data handling |
| Re-review | Every 12 months | Every 12 months | Every 6 months |

## 3. Automated checks

Run by the CI pipeline on every pull request
([reference pipeline](../.github/workflows/ci.yml)):

| Check | Finds | Reference tool |
|---|---|---|
| Secret scanning | Credentials and tokens in code and history | Gitleaks |
| Dependency audit | Dependencies with known vulnerabilities | pip-audit |
| Static analysis | Common insecure code patterns | Bandit, Ruff security rules |
| Lint and format | Defects and inconsistent style | Ruff |
| Tests | Regressions, and authorization rules expressed as tests | pytest |
| Container build | Images that do not build reproducibly | Docker |
| Image scan | Vulnerable operating system packages in the image | Trivy or Grype (recommended; not yet part of the reference pipeline) |

A clean automated run is necessary and far from sufficient. Scanners do not
understand what the application is for. They cannot tell that a purchasing
clerk should not see salaries.

## 4. Manual review

The reviewer works through three checklists and records every finding in the
[review report](../templates/review-report.md):

- [Security review](../checklists/security-review.md)
- [Performance review](../checklists/performance-review.md)
- [Standards review](../checklists/standards-review.md)

The order of attention that has proven most productive for AI-built
applications:

1. **Authorization.** For every route and every query: who may call it, and
   whose data does it return? Test with two users of different roles and
   scopes. Try changing an identifier in the URL.
2. **Authentication and session handling.** Is there any route that works
   without signing in? Any home-made login?
3. **Secrets and configuration.** Anything hard-coded? Debug mode? Default
   credentials? Permissive CORS?
4. **Input handling and data access.** SQL built by string concatenation, file
   uploads, HTML rendered from user input, calls to URLs supplied by users.
5. **Dependencies.** Does each package exist, is it the intended package, and
   is it maintained? AI assistants sometimes suggest packages that do not
   exist, and attackers register those names.
6. **What was not asked for.** Routes, features and files that are not in the
   spec.

### Severity

| Severity | Definition | Release rule |
|---|---|---|
| Critical | Exploitable without authentication, or exposes or alters sensitive data across users | Blocks release. If already in production, take offline. |
| High | Exploitable by an authenticated user to exceed their rights, or a missing required control | Blocks release. |
| Medium | Weakens a defense, needs other conditions to exploit | Fix before release, or exception with a date not more than 90 days out |
| Low | Hygiene, hardening, maintainability | Tracked in the backlog |

## 5. Remediation

Findings are fixed by the author with the AI assistant, by the reviewer, or
together, depending on the finding. Two rules:

- **A fix for a security finding comes with a test that fails without the
  fix.** Otherwise the next AI-assisted change can silently remove it.
- **Root causes go back into the instructions file.** If the assistant
  produced SQL by string concatenation, the project's
  [AGENTS.md](../templates/AGENTS.md) gets a rule against it. Recurring
  findings across applications become changes to the template, the training
  and the environment.

After remediation, the automated checks and the affected parts of the manual
review are repeated.

## 6. Staging validation

The application is deployed to staging by the pipeline. The author confirms it
against the acceptance criteria in the spec, using staging data. The reviewer
confirms sign-in, role enforcement, logging and the health check in the real
environment, because configuration differences between a laptop and the
platform are a common source of defects.

## 7. Release approval

Release requires the [release readiness checklist](../checklists/release-readiness.md):
no open Critical or High findings, exceptions recorded, backup and monitoring
configured, rollback identified, inventory updated, owner named.

The reviewer approves the production deployment in the pipeline. The approval,
the commit and the review report are linked in the inventory entry.

## 8. Operate and re-review

- Automated dependency updates are reviewed and merged at least monthly.
  Security updates rated High or Critical are applied within 7 days.
- Any change goes through the pipeline. Changes that touch authentication,
  authorization, data model or integrations trigger the manual review for the
  affected areas.
- A full re-review happens at the interval for the tier, and when the tier
  changes (new data, new integration, new audience).
- Access is removed when a person changes role or leaves, and a scheduled
  re-certification every six months is recommended (ENV-06).

## 9. Retire

An application with no owner, or unused for 90 days, is retired: access
removed, data exported or deleted according to its classification, secrets
revoked, DNS record removed, container and database removed, final backup
retained for the agreed period, inventory entry closed. Forgotten applications
are where unpatched vulnerabilities and orphaned credentials accumulate.

## Metrics

A small set, reported quarterly to the sponsor:

- Applications in inventory by status and tier.
- Findings by severity, found before release versus found in production.
- Median days from intake to release.
- Applications past their re-review date.
- Open exceptions past their expiry date.
- Date and result of the last restore test.
