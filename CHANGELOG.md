# Changelog

Notable changes to this method. Control and checklist identifiers are stable
across versions: items are added or retired, never renumbered.

## 0.1.0 - 2026-12

First public release.

- Environment standard (ENV-01 to ENV-32).
- Reference architecture with trust boundaries and stated limits.
- Review and release workflow with three risk tiers and a severity scale.
- Governance: roles, application inventory, data classification, rules for AI
  coding assistants, exceptions.
- Checklists: intake, security review, performance review, standards review,
  release readiness, server hardening.
- Templates: application spec, ADR, review report, application inventory,
  instructions file for AI coding assistants.
- Reference application (Python, Flask, PostgreSQL row-level security,
  Docker) with tests and a CI pipeline.
- Mapping to NIST SP 800-218 (SSDF) v1.1, OWASP Top 10:2025, OWASP ASVS 5.0,
  CIS Controls v8.1 and NIST CSF 2.0.

### Planned

- Revise the SSDF mapping when NIST SP 800-218 version 1.2 is final.
- Deliberately flawed sample application for reviewer training.
- Container image scanning and image signing in the reference pipeline.
- Deployment workflow examples for self-hosted container panels.
