# 1. Environment standard

This document defines the controls a hosting environment must satisfy before
an AI-built application is admitted to it. Controls are numbered `ENV-nn` and
are referenced by the checklists and by the framework mapping.

Each control has a level:

- **Required.** Must be in place. A gap needs a recorded exception
  ([governance, section 6](04-governance.md#6-exceptions)).
- **Required for Tier 3.** Must be in place for applications that handle
  personal data, regulated records or write to a system of record
  ([risk tiers](03-review-and-release-workflow.md#2-risk-tiers)).
- **Recommended.** Should be in place within the first year of operation.
  Where a control has a required part and a recommended part, the text marks
  each.

The standard is written for a company with no dedicated security staff. Where
a control can be met by configuration of a product the company already pays
for (the identity provider, the code hosting platform), that is preferred over
adding a new tool.

## 1.1 Identity and access

| ID | Control | Level |
|---|---|---|
| ENV-01 | Every application authenticates users through the corporate identity provider using OpenID Connect (authorization code flow). Applications do not store passwords and do not implement their own login. | Required |
| ENV-02 | Multi-factor authentication is enforced at the identity provider for every user who can reach an application, and for every administrator of the hosting platform, the code hosting organization and the DNS and domain registrar accounts. | Required |
| ENV-03 | Access to each application is granted through groups or application roles assigned in the identity provider, not through user lists maintained inside the application. Removing a person from the directory removes their access everywhere. | Required |
| ENV-04 | Authorization is enforced on the server for every request. Where users may see only part of the data (their department, their cost center, their customers), the restriction is enforced in the database with row-level security in addition to the application. | Required |
| ENV-05 | Administrative access to servers uses individual accounts with key-based SSH. Root login and password login over SSH are disabled. No shared administrator accounts. | Required |
| ENV-06 | Access rights to applications and to the platform are reviewed whenever a person changes role or leaves (required), and in a scheduled review at least every six months (recommended). | Required / Recommended |

## 1.2 Hosting and network

| ID | Control | Level |
|---|---|---|
| ENV-07 | Applications run as containers built from a reviewed Dockerfile. No application is installed directly on the host operating system. | Required |
| ENV-08 | Only the reverse proxy is exposed to the network (ports 80 and 443). Databases, administrative panels and application ports are not published on a public interface. Administrative panels are reachable only through a VPN, a private network or an identity-aware proxy. | Required |
| ENV-09 | All traffic uses TLS 1.2 or later with certificates renewed automatically. HTTP redirects to HTTPS. HSTS is enabled. | Required |
| ENV-10 | A host firewall denies inbound traffic by default (required). Because Docker manipulates firewall rules directly, the effective exposure should also be verified from outside the server with a port scan after every change to published ports (recommended). | Required / Recommended |
| ENV-11 | The host operating system is a supported release with automatic security updates enabled. The container runtime is kept within its supported versions. | Required |
| ENV-12 | Containers run as a non-root user, with all Linux capabilities dropped unless one is justified, with `no-new-privileges`, and with memory and CPU limits. The Docker socket is never mounted into an application container. | Required |
| ENV-13 | Internal applications that do not need to be reachable from the internet are not reachable from the internet. | Recommended |

## 1.3 Environments and data

| ID | Control | Level |
|---|---|---|
| ENV-14 | Production and staging are separate: separate containers, separate databases, separate credentials, separate hostnames. A staging credential cannot open a production database. | Required |
| ENV-15 | Staging does not contain production personal data. It uses synthetic data or a masked copy. | Recommended |
| ENV-16 | Each application has its own database and its own database role. The role used at runtime is not the owner of the schema, is not a superuser and cannot bypass row-level security. Schema changes run under a separate migration role. | Required |
| ENV-17 | Integrations with the ERP and other systems of record use a dedicated service account with the minimum permissions for the integration, read-only unless the application's approved spec says otherwise. | Required |
| ENV-18 | Data is classified ([governance, section 4](04-governance.md#4-data-classification)) and the classification of the most sensitive data an application touches is recorded in the inventory. | Required |

## 1.4 Secrets

| ID | Control | Level |
|---|---|---|
| ENV-19 | No secret is stored in source code, in a container image, in a committed `.env` file or in a prompt to an AI assistant. Secrets are injected at runtime by the hosting platform or a secrets manager. | Required |
| ENV-20 | Secret scanning runs before commit (pre-commit hook) and in CI, and push protection is enabled on the code hosting platform where available. | Required |
| ENV-21 | A secret that has been committed, pasted into a chat, or shown in a log is treated as compromised and rotated. Removing it from history is not sufficient. | Required |
| ENV-22 | Each environment and each application has distinct secrets. Secrets have a named owner and a rotation date in the inventory. | Required |

## 1.5 Source control and delivery

| ID | Control | Level |
|---|---|---|
| ENV-23 | All application code lives in the company's code hosting organization, not in personal accounts. The default branch is protected: changes arrive by pull request, with at least one review by someone other than the author, and with required status checks. | Required |
| ENV-24 | A CI pipeline runs on every pull request: linting, automated tests, static analysis, dependency vulnerability audit and secret scanning. A failing check blocks the merge. | Required |
| ENV-25 | Dependencies are pinned to exact versions, with hashes where the ecosystem supports it. Third-party CI actions are pinned to a full commit SHA. Automated dependency update pull requests are enabled. | Required |
| ENV-26 | Production is deployed only by the pipeline, from the protected default branch or a tagged release, after an explicit approval. Nobody deploys to production from a laptop. | Required |
| ENV-27 | Each release is traceable: the running container can be tied to a commit, a pull request, a review report and an approver. The previous release can be redeployed. | Required |

## 1.6 Logging, monitoring and recovery

| ID | Control | Level |
|---|---|---|
| ENV-28 | Applications write structured logs to standard output. Security events are logged with who, what, when and from where: sign-in, sign-out, access denied, changes to data of record, approvals, administrative actions, exports. Logs never contain secrets, tokens or full personal records. | Required |
| ENV-29 | Logs are retained for at least 90 days in a location the application itself cannot modify. | Required for Tier 3 |
| ENV-30 | Each application exposes a health endpoint. Uptime, TLS certificate expiry, disk usage and backup success are monitored, with alerts delivered to a person. | Required |
| ENV-31 | Databases and uploaded files are backed up at least daily, encrypted, with one copy outside the hosting provider (required). A restore into a clean environment should be tested at least quarterly with the result recorded, and recovery time and recovery point objectives written down per application (recommended). | Required / Recommended |
| ENV-32 | A one-page incident procedure exists: who decides, who is called, how an application is taken offline, how credentials are rotated, and what legal or contractual notification duties apply. | Recommended |

## 1.7 Verifying the standard

The environment is verified with the
[server hardening checklist](../checklists/server-hardening.md) when it is
built, after any change to the platform, and at least once a year. The result
is stored with the inventory.

Two verifications are best done from outside the environment, because the
controls they check are easy to believe and easy to get wrong. Both are
recommended practices that a new environment should plan to adopt early:

- **ENV-08 and ENV-10:** scan the server's public address from another network
  and confirm that only ports 80 and 443 answer.
- **ENV-31:** restore the latest backup into an empty database and run the
  application's tests against it.
