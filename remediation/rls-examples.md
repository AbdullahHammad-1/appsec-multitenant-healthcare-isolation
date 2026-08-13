# Row-Level Security: Defense in Depth

Illustrative example, generalized from the client's actual database engine, showing the pattern recommended as a second line of defense behind the application-layer middleware in [`tenant-scoping-middleware.md`](tenant-scoping-middleware.md).

## Why a second layer

The middleware fix closes the gap as long as every code path goes through it. Row-level security (RLS) makes tenant isolation a property of the database itself, so that even a future application bug, a new ORM bypass, a raw admin query, or a mistake in the middleware, cannot return cross-tenant rows.

## Illustrative policy (PostgreSQL syntax)

```sql
-- Enable RLS on a tenant-scoped table.
ALTER TABLE patients ENABLE ROW LEVEL SECURITY;

-- The application sets this session variable once per connection,
-- immediately after resolving the caller's tenant from their session.
-- SET app.current_tenant_id = 'tenant_a';

CREATE POLICY tenant_isolation_patients ON patients
    USING (tenant_id = current_setting('app.current_tenant_id')::text);
```

With this policy in place, a query that omits a `tenant_id` filter (the FIND-02 failure mode) still cannot return rows belonging to a different tenant, because the database itself enforces the filter regardless of what the application sent.

## Rollout note

RLS was rolled out table-by-table, verified against the test matrix in [`../test-matrix/`](../test-matrix/) after each table, rather than enabled platform-wide in one change, to catch any legitimate cross-tenant system process (for example, platform-level reporting) that would need an explicit, audited exception.
