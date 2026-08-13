# FIND-01 · Cross-Tenant IDOR on Patient and Appointment Records

**Severity:** Critical &nbsp;|&nbsp; **OWASP mapping:** A01:2021, Broken Access Control &nbsp;|&nbsp; **Status:** Fixed, verified

## Summary

`GET /api/patients/{id}` and `GET /api/appointments/{id}` resolved the requested record by primary key alone, with no check that the record's `tenant_id` matched the authenticated caller's tenant. A staff account belonging to one organization could read (and, on the edit endpoint, modify) another organization's patient records by supplying a different numeric ID.

## Reproduction (lab environment)

```bash
python tooling/tenant_isolation_harness.py --workflow view_patient_record
```

Confirmed against the two-tenant lab reproduction in [`../tooling/demo_target.py`](../tooling/demo_target.py); see the matrix rows for `view_patient_record` and `edit_patient_record` in [`../test-matrix/cross-tenant-access-matrix.csv`](../test-matrix/cross-tenant-access-matrix.csv).

## Impact

Any staff account on the platform could enumerate and read patient records belonging to every other organization, and in the case of the edit endpoint, alter clinical data belonging to a tenant they had no relationship with. This is the most severe finding in the engagement given the number of tenants and the sensitivity of the data class.

## Remediation

- Introduced a shared data-access layer that automatically applies `tenant_id` scoping derived from the server-side session on every read and write to a tenant-scoped table; see [`../remediation/tenant-scoping-middleware.md`](../remediation/tenant-scoping-middleware.md).
- Migrated the patient and appointment tables to enforce scoping at the database layer as a second line of defense; see [`../remediation/rls-examples.md`](../remediation/rls-examples.md).

## Retest

Both endpoints now return `404` (not `403`, to avoid confirming the record's existence to a non-owning tenant) for cross-tenant requests, verified across both directions in the matrix.
