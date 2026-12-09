# 5. Framework mapping

This method does not invent security requirements. It selects, from public
frameworks, the subset an SMB without security staff can operate, and puts
them in the order in which they are needed. This document shows where each
part comes from.

The mappings are the author's reading of each framework. They indicate where
a control contributes to a practice. They are not a claim of conformance or
certification, and none of the organizations named here has reviewed or
endorsed this work.

## Sources

| Framework | Version used | Publisher |
|---|---|---|
| Secure Software Development Framework (SSDF), NIST SP 800-218 | 1.1 (February 2022). A draft of version 1.2 was published for comment in December 2025; this mapping will be revised when it is final. | US National Institute of Standards and Technology |
| SSDF Community Profile for Generative AI, NIST SP 800-218A | July 2024 | NIST |
| NIST Cybersecurity Framework (CSF) | 2.0 (February 2024) | NIST |
| OWASP Top 10 | 2025 | OWASP Foundation |
| OWASP Application Security Verification Standard (ASVS) | 5.0 (2025) | OWASP Foundation |
| OWASP Top 10 for LLM Applications | Current edition | OWASP GenAI Security Project |
| CIS Critical Security Controls | 8.1 | Center for Internet Security |
| CIS Docker Benchmark | Current edition | Center for Internet Security |

Links:
[SSDF](https://csrc.nist.gov/projects/ssdf) ·
[CSF](https://www.nist.gov/cyberframework) ·
[OWASP Top 10](https://owasp.org/Top10/) ·
[ASVS](https://owasp.org/www-project-application-security-verification-standard/) ·
[OWASP GenAI Security Project](https://genai.owasp.org/) ·
[CIS Controls](https://www.cisecurity.org/controls) ·
[CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks)

## NIST SSDF (SP 800-218 v1.1)

| SSDF practice | Where this method addresses it |
|---|---|
| **PO.1** Define security requirements for software development | Environment standard; security checklist; risk tiers |
| **PO.2** Implement roles and responsibilities | Governance, section 1; training outline |
| **PO.3** Implement supporting toolchains | ENV-23 to ENV-27; reference CI pipeline |
| **PO.4** Define and use criteria for software security checks | Severity table and release rules; release readiness checklist |
| **PO.5** Implement and maintain secure environments for software development | ENV-05, ENV-14, ENV-19 to ENV-22; rules for AI coding assistants |
| **PS.1** Protect all forms of code from unauthorized access and tampering | ENV-02, ENV-23 |
| **PS.2** Provide a mechanism for verifying software release integrity | ENV-25, ENV-27 (partial: releases are traceable to a commit; images are not signed in the baseline) |
| **PS.3** Archive and protect each software release | ENV-27 |
| **PW.1** Design software to meet security requirements and mitigate security risks | Application spec with data, roles and threat model by tier |
| **PW.2** Review the software design to verify compliance with security requirements and risk information | Intake; Tier 3 second reviewer; architecture decision records |
| **PW.4** Reuse existing, well-secured software when feasible instead of duplicating functionality | ENV-01 (identity provider instead of home-made login); reference application; dependency checks |
| **PW.5** Create source code by adhering to secure coding practices | AI assistant instructions file; security checklist |
| **PW.6** Configure the compilation, interpreter, and build processes to improve executable security | Dockerfile rules (ENV-12); pinned dependencies (ENV-25) |
| **PW.7** Review and/or analyze human-readable code to identify vulnerabilities and verify compliance with security requirements | Pull request review (ENV-23); static analysis (ENV-24); manual review |
| **PW.8** Test executable code to identify vulnerabilities and verify compliance with security requirements | Automated tests including authorization tests; staging validation |
| **PW.9** Configure software to have secure settings by default | Reference application defaults; SEC items on configuration |
| **RV.1** Identify and confirm vulnerabilities on an ongoing basis | Dependency audit in CI and scheduled; automated update pull requests; re-review |
| **RV.2** Assess, prioritize, and remediate vulnerabilities | Severity table; patch timelines in "Operate and re-review" |
| **RV.3** Analyze vulnerabilities to identify their root causes | Remediation rule: root causes go back into the instructions file, template and training |

SP 800-218A is addressed to organizations that develop AI models. Companies
using this method are consumers of AI models, not producers, so only its
guidance on treating AI-generated code as code that requires the same review
as any other applies, which is the basis of the rules for AI coding
assistants.

## OWASP Top 10:2025

| Category | Security checklist items | Environment controls |
|---|---|---|
| A01 Broken Access Control | SEC-06 to SEC-12 | ENV-03, ENV-04, ENV-16 |
| A02 Security Misconfiguration | SEC-18 to SEC-23 | ENV-08 to ENV-12 |
| A03 Software Supply Chain Failures | SEC-29 to SEC-32 | ENV-23 to ENV-27 |
| A04 Cryptographic Failures | SEC-04, SEC-15, SEC-18 | ENV-09, ENV-19, ENV-31 |
| A05 Injection | SEC-13, SEC-14, SEC-16 | |
| A06 Insecure Design | Spec, risk tier, threat model | ENV-14, ENV-17 |
| A07 Authentication Failures | SEC-01 to SEC-05 | ENV-01, ENV-02 |
| A08 Software or Data Integrity Failures | SEC-16, SEC-31 | ENV-25, ENV-26 |
| A09 Security Logging and Alerting Failures | SEC-26, SEC-27 | ENV-28 to ENV-30 |
| A10 Mishandling of Exceptional Conditions | SEC-28 | |

## OWASP ASVS 5.0

The security checklist is a selection, not a full ASVS assessment. Chapters
that informed it:

| ASVS chapter | Checklist items |
|---|---|
| V1 Encoding and Sanitization | SEC-13, SEC-14 |
| V2 Validation and Business Logic | SEC-11, SEC-12 |
| V3 Web Frontend Security | SEC-14, SEC-20, SEC-21 |
| V4 API and Web Service | SEC-07, SEC-22 |
| V5 File Handling | SEC-17 |
| V6 Authentication | SEC-01, SEC-02 |
| V7 Session Management | SEC-03 to SEC-05 |
| V8 Authorization | SEC-06 to SEC-11 |
| V10 OAuth and OIDC | SEC-01, SEC-02 |
| V11 Cryptography, V12 Secure Communication | SEC-15 (with ENV-09 for transport) |
| V13 Configuration | SEC-18, SEC-19, SEC-23 |
| V14 Data Protection | SEC-24, SEC-25, SEC-27 |
| V15 Secure Coding and Architecture | SEC-16, SEC-29 to SEC-32 |
| V16 Security Logging and Error Handling | SEC-26 to SEC-28 |

For Tier 3 applications, a fuller assessment against ASVS Level 2 is
recommended.

## OWASP Top 10 for LLM Applications

Applies to applications that call a language model at runtime. Checklist
items SEC-33 to SEC-37 cover the risks most relevant to internal business
applications: prompt injection (SEC-36), improper handling of model output
(SEC-33), disclosure of sensitive information (SEC-34, SEC-37), excessive
agency (SEC-35) and unbounded consumption (SEC-37). The remaining entries
concern model training and supply, which are the model provider's
responsibility in this setting.

## CIS Critical Security Controls v8.1

The environment standard draws mainly on Implementation Group 1, the set CIS
describes as essential cyber hygiene for small organizations.

| CIS Control | Where this method addresses it |
|---|---|
| 2 Inventory and Control of Software Assets | Application inventory |
| 3 Data Protection | Data classification; ENV-15, ENV-18, ENV-31 |
| 4 Secure Configuration of Enterprise Assets and Software | ENV-07 to ENV-12; server hardening checklist |
| 5 Account Management | ENV-03, ENV-05, ENV-06 |
| 6 Access Control Management | ENV-01 to ENV-04 |
| 7 Continuous Vulnerability Management | ENV-11, ENV-24, ENV-25; patch timelines |
| 8 Audit Log Management | ENV-28, ENV-29 |
| 11 Data Recovery | ENV-31 |
| 12 Network Infrastructure Management | ENV-08, ENV-10, ENV-13 |
| 14 Security Awareness and Skills Training | Training outline |
| 15 Service Provider Management | Rules for AI services in data classification |
| 16 Application Software Security | Review and release workflow; checklists; CI pipeline |
| 17 Incident Response Management | ENV-32; governance, section 7 |

Controls not covered by this method, because they concern the wider company
network and endpoints rather than the application environment: 1, 9, 10, 13
and 18.

## NIST Cybersecurity Framework 2.0

| Function | Where this method contributes |
|---|---|
| Govern | Governance document: roles, policy, exceptions, risk acceptance |
| Identify | Application inventory, data classification, risk tiers |
| Protect | Environment standard, sections 1.1 to 1.5 |
| Detect | ENV-28 to ENV-30 |
| Respond | ENV-32; governance, section 7 |
| Recover | ENV-31 |
