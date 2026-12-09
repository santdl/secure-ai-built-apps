# Release readiness checklist

Completed by the reviewer immediately before approving a production
deployment. Every box is ticked or the release does not happen.

## Review

- [ ] REL-01 The review report is complete for the application's risk tier.
- [ ] REL-02 No open Critical or High finding.
- [ ] REL-03 Every open Medium finding has a recorded exception with an owner and an expiry date.
- [ ] REL-04 Tier 3: the second reviewer has signed off authorization and data handling, and the sponsor has approved.

## Build

- [ ] REL-05 The commit to be deployed is on the protected default branch and all required checks passed on that commit.
- [ ] REL-06 The image deployed to production is the image that was validated in staging.
- [ ] REL-07 Database migrations have run in staging against a copy of the production schema.

## Environment

- [ ] REL-08 Production secrets are set in the platform, distinct from staging, and recorded in the inventory with an owner and rotation date.
- [ ] REL-09 The identity provider registration has the production redirect address only, and access is assigned by group or role to the intended users.
- [ ] REL-10 The database runtime role has least privilege and row-level security is active where the spec requires it.
- [ ] REL-11 TLS works, HTTP redirects to HTTPS, and an external port scan shows only 80 and 443.
- [ ] REL-12 Backup is scheduled and the first backup has been restored successfully.
- [ ] REL-13 Uptime and certificate monitoring are active, and alerts reach a named person.

## Operation

- [ ] REL-14 The application owner has validated the application in staging against the acceptance criteria.
- [ ] REL-15 The rollback is identified: the previous image tag, and whether the migrations are reversible.
- [ ] REL-16 Users know where to report a problem.
- [ ] REL-17 The inventory entry is updated: status, release, report link, next review date.

Approved by: ____________________  Date: __________  Commit: __________
