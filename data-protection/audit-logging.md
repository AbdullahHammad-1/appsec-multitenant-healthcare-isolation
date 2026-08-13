# Audit Logging Review

## What was found

Access to patient records was not consistently logged with enough detail to reconstruct who accessed what, when, on behalf of which tenant. This mattered specifically because it meant the platform had no independent way to detect that the cross-tenant access described in [`../findings/FIND-01-cross-tenant-idor.md`](../findings/FIND-01-cross-tenant-idor.md) had ever occurred, short of a report from an affected tenant.

## Remediation

- Added structured audit log entries for every read and write to a tenant-scoped clinical resource: actor, actor's tenant, target resource, target resource's tenant, and outcome (allowed/denied).
- Added an alert rule specifically for the pattern that would indicate the FIND-01 class of issue recurring: a logged access where the actor's tenant and the target resource's tenant differ.
- Retained audit logs per the client's data-retention policy, separate from application logs, so they can't be pruned by routine log rotation.

## Why this is listed separately from the access-control fixes

Fixing the access-control gap prevents the leak going forward. Audit logging is what would have let the client detect and scope a leak that happened *before* the fix, and gives ongoing assurance that the fix is holding, not just at retest time but continuously.
