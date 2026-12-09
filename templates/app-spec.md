# Application spec: <name>

Written by the application owner before building, updated when the
application changes. One to two pages. This is what the reviewer compares the
application against, and what the AI assistant is given as its brief.

| | |
|---|---|
| Application owner | |
| Data owner | |
| Date / version | |
| Risk tier (set by reviewer) | |

## 1. Purpose

What problem does this solve, for whom, and how is it handled today?

## 2. Users and roles

| Role | Who (group in the directory) | May | May not |
|---|---|---|---|
| | | | |

Should users see only part of the data (their department, cost center,
customers)? State the rule in one sentence per role.

## 3. Data

| Data | Source | Read / write | Classification | Retention |
|---|---|---|---|---|
| | | | | |

Is this application the official record of anything? If not, which system is?

## 4. Connections

| System | Direction | Account used | What happens if it is down |
|---|---|---|---|
| | | | |

Does the application call an AI model at runtime? Which service, with which
data, and what may the model do?

## 5. Main flows

Three to six numbered flows in plain language. For approvals: who requests,
who approves, at how many levels, what happens on rejection.

## 6. What it must never do

The abuse cases. Examples: "A requester must never approve their own
request." "Nobody outside Finance may see salary lines." "It must never write
to the ERP."

## 7. Threat model (Tier 2: brief. Tier 3: complete.)

| What could go wrong | How it is prevented | How it would be detected |
|---|---|---|
| | | |

## 8. Operation

- Expected users and data volume in one year:
- Acceptable downtime (recovery time objective):
- Acceptable data loss (recovery point objective):
- Response time target for the main pages:

## 9. Acceptance criteria

The checks the owner will perform in staging before asking for release.

- [ ]
