# Data Partitioning Review

## How tenant scoping was supposed to work

Every tenant-scoped table carried a `tenant_id` column, and the intended pattern was: derive `tenant_id` from the authenticated caller's session server-side, then include it in every query's `WHERE` clause. The application's own internal style guide documented this pattern.

## What the review found

The pattern was followed inconsistently across the codebase:

1. **Object-ID-only lookups.** Several endpoints fetched a record by its primary key (`GET /api/patients/{id}`) without an additional `tenant_id` filter, trusting that a caller would only ever know IDs belonging to their own tenant. IDs were sequential integers, so this trust was unfounded. See [`../findings/FIND-01-cross-tenant-idor.md`](../findings/FIND-01-cross-tenant-idor.md).
2. **Missing scoping in newer, fast-shipped endpoints.** A subset of endpoints added after the original data-access layer was written bypassed the shared query helper that applied `tenant_id` scoping automatically, and issued raw queries instead. See [`../findings/FIND-02-missing-query-scoping.md`](../findings/FIND-02-missing-query-scoping.md).
3. **Caching layer unaware of tenant boundaries.** A response-caching layer, added purely for performance, cached by resource ID without including `tenant_id` in the cache key, so a cache hit could serve one tenant's cached response to a different tenant requesting the same numeric ID. See [`../findings/FIND-03-tenant-cache-bleed.md`](../findings/FIND-03-tenant-cache-bleed.md).

## Systematic testing, not spot-checks

Because the gaps above didn't share a single root cause, spot-checking a handful of endpoints would have missed most of them. The review instead built a two-tenant test harness and ran every tenant-scoped workflow through it as both "tenant A" and "tenant B," recording every case where tenant B's session could see or affect tenant A's data. Full results: [`../test-matrix/cross-tenant-access-matrix.csv`](../test-matrix/cross-tenant-access-matrix.csv).
