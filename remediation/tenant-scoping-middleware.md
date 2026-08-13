# Tenant-Scoping Middleware

The primary architectural fix: a shared data-access layer that every tenant-scoped read and write is required to go through, rather than relying on each endpoint author to remember to add a `tenant_id` filter.

## Design

```mermaid
flowchart LR
    REQ["Incoming request"] --> SESS["Resolve tenant_id\nfrom server-side session"]
    SESS --> HELPER["Shared data-access helper\n(tenant_id injected automatically)"]
    HELPER --> DB[("Database")]
    HELPER -.->|"bypass not possible:\nraw client access removed\nfrom application code"| DB
```

## Key properties

1. **Tenant ID is never accepted from the client.** It is derived exclusively from the authenticated session, server-side, on every request.
2. **The helper is the only sanctioned path to tenant-scoped tables.** Direct database client usage against those tables was removed from the application code, so there is no bypass path left to accidentally reach for, which is what closes FIND-02 structurally rather than just patching the specific endpoints that were found.
3. **Enforced in CI.** [`../tooling/query_scoping_linter.py`](../tooling/query_scoping_linter.py) (a simplified stand-in for the client's real, ORM-aware CI check) flags any new code that queries a tenant-scoped table outside the helper.

## Relationship to the database-level fix

This middleware is the primary control. [`rls-examples.md`](rls-examples.md) documents the database-level row-level-security policies added as defense in depth, so that even a future bug bypassing the middleware would still be caught at the database layer.
