# 6. Training outline

The method depends on business users knowing what the environment will and
will not do for them. This outline covers two short sessions. It is written
to be delivered inside a company or to a group of companies through an
industry association.

## Session A: Building with AI assistants, safely (business users, 2 hours)

**Audience:** managers and process owners who build or want to build internal
tools with an AI assistant. No programming background assumed.

**Outcomes.** After the session a participant can:

1. Explain why a working application is not the same as a safe one.
2. Decide what data may and may not be given to an AI assistant.
3. Write a one-page spec that a reviewer can use.
4. Start a project inside the standard using the template and the
   instructions file.
5. Describe what happens between "it works" and "it is in production".

**Agenda**

| Time | Topic | Material |
|---|---|---|
| 15 min | What goes wrong: four short, anonymized examples (a page with no sign-in, a key in the code, a user who can see every department, an app that stops at 20 users) | Security and performance checklists |
| 20 min | Data: the four classes, and what never goes into a prompt | Governance, sections 4 and 5 |
| 25 min | The spec before the prompt: purpose, users and roles, data, connections, what it must never do | Application spec template |
| 30 min | Exercise: write the spec for a tool you want, then start it from the reference application with the instructions file | Reference application, AGENTS.md |
| 20 min | The path to production: intake, tiers, what the reviewer looks at, what you will be asked | Workflow, intake checklist |
| 10 min | Your responsibilities as application owner | Governance, section 1 |

## Session B: Reviewing AI-built applications (technical staff, 3 hours)

**Audience:** the IT generalist, developer or external provider who will act
as reviewer or platform owner.

**Outcomes.** After the session a participant can:

1. Assign a risk tier from an intake.
2. Run and interpret the automated checks.
3. Perform the authorization review with two test users.
4. Write findings with severity and a release decision.
5. Verify the environment from outside.

**Agenda**

| Time | Topic | Material |
|---|---|---|
| 20 min | How AI-built code fails differently: missing controls, invented dependencies, plausible but wrong authorization, leftovers | Workflow, section 4 |
| 30 min | The environment standard and the reference architecture | Docs 1 and 2 |
| 30 min | Automated checks: reading the output of secret, dependency and static analysis scans; what they miss | CI pipeline |
| 60 min | Exercise: review a sample application with planted flaws against the security checklist (the sample is prepared by the instructor; one is planned for this repository) | Security checklist, review report template |
| 20 min | Row-level security in PostgreSQL: the pattern and how to test it | Reference application, `db/` |
| 20 min | Verifying from outside: port scan, headers, restore test | Server hardening checklist |

## Measuring whether training worked

- Share of new applications that arrive at intake with a spec.
- Findings per application at first review, by category, over time.
- Number of applications found in use without review.
