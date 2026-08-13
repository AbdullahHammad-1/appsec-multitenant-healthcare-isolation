# FIND-03 · Tenant Cache Bleed

**Severity:** High &nbsp;|&nbsp; **OWASP mapping:** A01:2021, Broken Access Control (via a caching-layer bypass) &nbsp;|&nbsp; **Status:** Fixed, verified

## Summary

A response-caching layer, added for read performance on frequently-accessed patient records, cached by resource ID only. Because the cache sat between the client and the application's own authorization checks, once a response for a given ID was cached, a *different* tenant's request for that same numeric ID could receive the cached response without the authorization check re-running, since the cache short-circuited the request before it reached that logic.

## Why this was distinct from FIND-01

FIND-01 was a missing check. This was a correct check that a caching layer, added independently and later, silently bypassed. It's included as a separate finding because the fix and the underlying lesson are different: this isn't about adding an authorization check, it's about making sure a performance optimization can never sit in front of one.

## Reproduction (lab environment)

The matrix row `view_patient_record_cached` in [`../test-matrix/cross-tenant-access-matrix.csv`](../test-matrix/cross-tenant-access-matrix.csv) specifically issues the request twice, once from tenant A to warm the cache, then once from tenant B, to isolate this failure mode from the direct-access failure in FIND-01.

## Remediation

- Changed the cache key to include `tenant_id`, so a cache entry can only ever be served back to requests from the same tenant.
- As a policy matter, added a review requirement: any new caching layer touching tenant-scoped data must be reviewed for cache-key correctness before deployment, not just for performance impact.

## Retest

Repeated the two-request sequence (tenant A warms cache, tenant B requests the same ID) post-fix; tenant B's request missed the cache entirely and correctly received a deny, confirming the cache key change closed the bleed.
