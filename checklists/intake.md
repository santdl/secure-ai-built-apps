# Intake checklist

Completed by the application owner with the reviewer, before any review
starts. The answers decide the [risk tier](../docs/03-review-and-release-workflow.md#2-risk-tiers).

## The application

- [ ] INT-01 Name and one-sentence purpose.
- [ ] INT-02 Application owner (a person, not a department) and data owner.
- [ ] INT-03 A [spec](../templates/app-spec.md) exists and matches what was built.
- [ ] INT-04 Who will use it: which roles or groups, roughly how many people.
- [ ] INT-05 Is anyone already using it for real work? Since when, with what data?

## Data

- [ ] INT-06 What data does it read? From where?
- [ ] INT-07 What data does it create or change? Is it the official record of anything?
- [ ] INT-08 Highest [classification](../docs/04-governance.md#4-data-classification) of data involved.
- [ ] INT-09 Does it hold personal data? Of whom? For what purpose?
- [ ] INT-10 Should different users see different data (by department, cost center, customer)?
- [ ] INT-11 How long must data be kept? Who may delete it?

## Connections

- [ ] INT-12 Systems it connects to (ERP, CRM, email, file shares, external APIs) and whether it reads or writes.
- [ ] INT-13 Does it call an AI model at runtime? Which service, with what data?
- [ ] INT-14 Does it need to be reachable from outside the company network?

## How it was built

- [ ] INT-15 Which AI assistant and plan were used. Was any real company data or any credential pasted into it?
- [ ] INT-16 Where is the code now? (Laptop, personal account, company organization.)
- [ ] INT-17 Where does it run now? (Laptop, free hosting tier, company environment.)
- [ ] INT-18 Languages, frameworks and database used. Deviations from the reference stack.
- [ ] INT-19 Are there automated tests?

## Impact

- [ ] INT-20 What happens if it is unavailable for a day? For a week?
- [ ] INT-21 What happens if it shows wrong numbers and nobody notices?
- [ ] INT-22 What happens if everything in it becomes public?

## Outcome (reviewer)

- [ ] INT-23 Risk tier assigned, with the reason.
- [ ] INT-24 Entered in the inventory with status `in review` (or `unreviewed` if in use).
- [ ] INT-25 Immediate actions if already exposed: take offline, rotate pasted credentials (ENV-21), move code into the company organization.
