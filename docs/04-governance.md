# 4. Governance

The minimum set of rules that lets a company say, at any moment, which
AI-built applications exist, who answers for each one and what data it
touches.

## 1. Roles

Small companies combine roles. What matters is that each responsibility has a
name next to it, and that nobody approves their own work.

| Role | Responsibilities |
|---|---|
| **Sponsor** (owner, general manager or a director) | Approves this policy. Accepts risk: signs exceptions for High findings and all Tier 3 releases. Receives the quarterly metrics. |
| **Platform owner** | Builds and maintains the environment to the standard. Holds administrative access. Runs backups, restore tests and patching. |
| **Reviewer** | Assigns the risk tier, performs the review, approves releases. May be the platform owner. May not review an application they wrote. |
| **Application owner** (the business user who built or requested the app) | Writes the spec. Answers for what the application does and who has access. Validates in staging. Confirms access lists at each re-certification. |
| **Data owner** (head of the department whose data is used) | Approves the application's use of that data and its classification. |

For Tier 3 applications, a second person reviews authorization and data
handling. In a company with one technical person, that second reviewer is
external.

## 2. Application inventory

Every application is recorded before it receives production data, including
applications discovered already in use. The inventory is the single source of
truth. An application that is not in it does not run in the environment.

Minimum fields ([template](../templates/app-inventory.csv)):

- Name, purpose, application owner, data owner
- Status: `unreviewed`, `in review`, `production`, `retired`
- Risk tier and data classification
- Users (groups or roles), approximate count
- Integrations and service accounts
- Repository, production and staging URLs
- Last review date, report link, next review date
- Open exceptions
- Backup location, recovery time and recovery point objectives, last restore test
- Secrets owner and next rotation date

## 3. Rules for building

1. Anyone may prototype with an approved AI assistant using synthetic or
   non-sensitive data.
2. No application receives real company data, or is shared with other users,
   until it is in the inventory.
3. No application is used for real work until it has passed review for its
   tier and been deployed by the pipeline to the standard environment.
4. Applications are not hosted on personal accounts, personal devices or free
   tiers of hosting services.
5. Code lives in the company's code hosting organization from the first
   commit.

## 4. Data classification

| Class | Examples | Handling |
|---|---|---|
| **Public** | Published catalogs, marketing material | No restriction |
| **Internal** | Procedures, non-sensitive operational data | Company users only |
| **Confidential** | Prices, costs, margins, customer and supplier lists, designs, production data | Need-to-know by role. Encrypted in transit and in backups. Not given to AI services without a contract that excludes training on the data. |
| **Restricted** | Personal data of employees, customers or patients; credentials; regulated quality and design records; data subject to contractual or legal controls | Tier 3. Row-level access control. Should not be present in staging. Not sent to an AI service unless the data owner and sponsor have approved that specific use and a suitable agreement is in place. |

## 5. Rules for AI coding assistants

The assistant is treated as a fast, well-read contributor with no knowledge of
the company's rules and no accountability. Its output is a proposal.

**What the assistant may be given**

- Source code of the application being built.
- The spec, the instructions file and this standard.
- Synthetic data and schemas.
- Confidential data only through a service whose terms the company has
  reviewed: no training on customer data, defined retention, defined
  processing location.

**What the assistant is never given**

- Production credentials, API keys, connection strings or tokens.
- Restricted data, unless section 4 has been satisfied for that use.
- Write access to production systems, the production database or the
  deployment pipeline's secrets.
- Unattended permission to run commands on a machine that holds credentials
  for production.

**How its output is handled**

- All code reaches the default branch through a pull request reviewed by a
  person. The author is accountable for code they did not type.
- Every dependency the assistant proposes is checked: it exists, it is the
  intended package, it is maintained.
- The project carries an [instructions file](../templates/AGENTS.md) that
  states the standard's rules so the assistant applies them from the start.
- Agentic tools (assistants that read files and run commands by themselves)
  run with the least permission that lets them work, in the project
  directory, without access to other repositories or to stored secrets.
  Content they read from the web, from tickets or from files is treated as
  untrusted input that may contain instructions meant to mislead them.

**Applications that call AI models at runtime** (chat features, document
analysis, agents) are at least Tier 2 and are additionally reviewed against
the OWASP Top 10 for LLM Applications: model output is untrusted input, the
model receives only the data the current user may see, and any action the
model can trigger is limited, logged and reversible or confirmed by a person.

## 6. Exceptions

An exception is a recorded decision to operate with a known gap. It contains:

- The control or finding not met, and why.
- The risk in plain language.
- Compensating measures.
- The person accepting the risk (reviewer for Medium, sponsor for High).
- An expiry date, at most 90 days for findings and 12 months for environment
  controls, after which it is fixed or explicitly renewed.

Critical findings cannot be accepted by exception.

## 7. Incidents

Anyone who suspects that an application has exposed data, been accessed by
the wrong person or behaved in a way that could harm the company reports it
to the platform owner at once. The platform owner follows the incident
procedure (ENV-32) or, where none is written yet, these steps: contain (take offline, revoke sessions and credentials),
preserve logs, assess what data was involved, notify the sponsor, and
determine with counsel whether customers, partners or authorities must be
notified. Every incident ends with a written review that feeds changes back
into this standard.
