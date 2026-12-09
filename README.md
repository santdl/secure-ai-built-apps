# Secure AI-Built Apps: an environment standard for small and medium businesses

A practical method for small and medium businesses (SMBs) that want to let
managers and process owners build internal applications with AI coding
assistants without creating unreviewed, unowned and insecure software.

The method assumes the typical SMB situation: no dedicated security team, one
or two technical people at most, and business users who already produce working
applications with AI assistants faster than anyone can review them.

It has four parts:

1. **Environment standard.** The controls a hosting environment must satisfy
   *before* the first AI-built application is admitted to it.
2. **Reference architecture.** One opinionated, low-cost way to satisfy the
   standard with containers on a single server, corporate single sign-on and a
   managed delivery pipeline.
3. **Review and release workflow.** How an application built by a business
   user moves from "works on my laptop" to production, with checklists for
   security, performance and conformance to the standard.
4. **Governance.** Who owns what, how applications are inventoried and
   risk-tiered, what AI assistants may and may not be given, and how exceptions
   are recorded.

Everything is mapped to public frameworks so that a reviewer, auditor or
customer can trace each control to a recognized source: NIST SP 800-218 (Secure
Software Development Framework, SSDF), the OWASP Top 10:2025, the OWASP
Application Security Verification Standard (ASVS) 5.0 and the CIS Critical
Security Controls v8.1. See [docs/05-framework-mapping.md](docs/05-framework-mapping.md).

## Who this is for

- Manufacturers and other process-intensive companies of roughly 50 to 500
  employees, especially those in regulated supply chains.
- The person who ends up responsible for "the apps people are building with
  AI", whatever their title is.
- Consultants and IT service providers who support such companies.

It is not a substitute for a security program, a penetration test or legal
advice on regulatory obligations. It is a baseline that an SMB can actually
operate.

## Repository map

| Path | Contents |
|---|---|
| [docs/01-environment-standard.md](docs/01-environment-standard.md) | The environment controls (ENV-01 to ENV-32) |
| [docs/02-reference-architecture.md](docs/02-reference-architecture.md) | Reference architecture and trust boundaries |
| [docs/03-review-and-release-workflow.md](docs/03-review-and-release-workflow.md) | Intake, risk tiering, review, release, operation, retirement |
| [docs/04-governance.md](docs/04-governance.md) | Roles, inventory, data classification, AI assistant rules, exceptions |
| [docs/05-framework-mapping.md](docs/05-framework-mapping.md) | Mapping to NIST SSDF, OWASP, CIS Controls, NIST CSF |
| [docs/06-training-outline.md](docs/06-training-outline.md) | Training outline for business users who build with AI |
| [checklists/](checklists/) | Intake, security, performance, standards, release and server hardening checklists |
| [templates/](templates/) | Application spec, ADR, review report, app inventory, AI assistant instructions |
| [reference/](reference/) | Minimal reference application (Python, Flask, PostgreSQL, Docker) that passes the checklists |
| [.github/workflows/ci.yml](.github/workflows/ci.yml) | The CI pipeline the standard requires, applied to the reference application |

## How to use it

**If you are setting up an environment:** read the environment standard, then
the reference architecture. Complete the
[server hardening checklist](checklists/server-hardening.md) and record every
deviation as an exception (see governance).

**If someone hands you an AI-built app:** start at the
[intake checklist](checklists/intake.md), assign a risk tier, and follow the
workflow. The tier decides how deep the review goes.

**If you are building an app with an AI assistant:** copy
[templates/AGENTS.md](templates/AGENTS.md) into your project so the assistant
works inside the standard from the first prompt, write the
[spec](templates/app-spec.md) before the code, and start from
[reference/](reference/).

## Design principles

1. **Prepare the environment first.** Most findings in AI-built apps are the
   absence of things the app author never thought to ask for: authentication,
   authorization, backups, logs. The environment supplies them by default so
   the app does not have to invent them.
2. **Review depth follows risk.** A read-only dashboard over non-sensitive
   data and an approval workflow that writes to the ERP do not get the same
   review.
3. **Automate what a machine can check; spend human time on what it cannot.**
   Scanners find hard-coded secrets and vulnerable dependencies. Only a person
   can decide whether a user should be able to see another department's rows.
4. **The author stays the owner.** The business user who built the app remains
   accountable for what it does. The reviewer is accountable for how it runs.
5. **Every exception is written down, owned and dated.**

## Status and scope

Version 0.1.0, first public release (December 2026). See [CHANGELOG.md](CHANGELOG.md).

The method consolidates practices applied by the author in a production
environment at a regulated manufacturer. No information belonging to that
company, its systems or its users is included here. The reference
implementation was written for this repository.

The reference stack (Python, Flask, PostgreSQL, Docker, a self-hosted container
platform, Microsoft Entra ID, GitHub Actions) is one way to meet the standard.
The standard itself is stack-neutral.

## License

Documentation, checklists and templates: [CC BY 4.0](LICENSE-docs.md).
Code under `reference/` and `.github/`: [MIT](LICENSE).

## Author

Dante Luis dos Santos ([github.com/santdl](https://github.com/santdl)).
Feedback and corrections are welcome through issues; see
[CONTRIBUTING.md](CONTRIBUTING.md). To report a security problem in the
reference code, see [SECURITY.md](SECURITY.md).
