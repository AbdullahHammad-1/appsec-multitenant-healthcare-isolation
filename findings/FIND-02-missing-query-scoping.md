# FIND-02 · Missing Tenant Scoping in Newer Endpoints

**Severity:** High &nbsp;|&nbsp; **OWASP mapping:** A01:2021, Broken Access Control &nbsp;|&nbsp; **Status:** Fixed, verified

## Summary

The application had a shared query helper that applied `tenant_id` scoping automatically to most data access. A subset of endpoints added later, primarily around document access, bypassed this helper in favor of raw queries written directly against the database client, and omitted the scoping filter in the process. This is the finding behind the `download_document` row in [`../test-matrix/cross-tenant-access-matrix.csv`](../test-matrix/cross-tenant-access-matrix.csv).

## Root cause

Not a deliberate omission: the shared helper existed and was documented, but nothing enforced its use, so a developer under time pressure writing a new endpoint could reach for a direct query instead without any signal that they'd stepped outside the safe pattern.

## Remediation

- Rewrote the affected endpoints to use the shared, tenant-scoped data-access layer.
- Added a static-analysis check ([`../tooling/query_scoping_linter.py`](../tooling/query_scoping_linter.py)) that flags any direct database query against a known tenant-scoped table that doesn't go through the shared helper, run in CI so this class of gap can't reappear silently.

## Retest

The linter was run against the full codebase post-fix and returned zero flags on tenant-scoped tables; the previously-open `download_document` row now denies cross-tenant access.
