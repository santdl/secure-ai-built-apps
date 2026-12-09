# Standards review checklist

Checks that the application fits the environment and can be maintained by
someone other than its author, including the next AI-assisted change.

## Repository

- [ ] STD-01 The code is in the company organization, with the default branch protected (ENV-23).
- [ ] STD-02 A README states what the application does, how to run it locally and how to run the tests.
- [ ] STD-03 The spec is in the repository and matches the application.
- [ ] STD-04 Decisions that are not obvious are recorded as [ADRs](../templates/adr-template.md).
- [ ] STD-05 The AI assistant [instructions file](../templates/AGENTS.md) is present and current.
- [ ] STD-06 `.gitignore` and `.dockerignore` exclude environment files, local databases, caches and editor folders. An `.env.example` lists every variable with no real values.

## Structure and stack

- [ ] STD-07 The application uses the reference stack, or the deviation is justified in an ADR.
- [ ] STD-08 Configuration comes only from environment variables. The same image runs in staging and production.
- [ ] STD-09 Authentication, authorization, database access and logging use the shared patterns from the reference application, not a new invention.
- [ ] STD-10 Dependencies are declared in one place and pinned (ENV-25).
- [ ] STD-11 The database schema is created by migrations in the repository, not by hand.
- [ ] STD-12 A health endpoint exists and needs no authentication.

## Quality

- [ ] STD-13 Linting and formatting pass with the standard configuration.
- [ ] STD-14 Tests exist for the main flows and for every authorization rule: at least one test per role proving what it cannot do.
- [ ] STD-15 The CI pipeline is the standard pipeline and all checks are required for merge.
- [ ] STD-16 No dead code, commented-out blocks, duplicate implementations of the same function or files unrelated to the application. AI assistants leave these behind after several iterations.
- [ ] STD-17 Names, messages and interface text are consistent and in the language the users work in.

## Operation

- [ ] STD-18 Logs are structured and go to standard output (ENV-28).
- [ ] STD-19 Staging and production are both configured in the platform with separate databases and secrets (ENV-14).
- [ ] STD-20 Backup, monitoring and alerts are configured for this application (ENV-30, ENV-31).
- [ ] STD-21 The application follows the company's visual identity and uses the shared navigation and sign-in experience.
- [ ] STD-22 The inventory entry is complete.
