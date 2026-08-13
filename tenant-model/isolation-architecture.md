# Tenant Isolation Architecture (Redacted)

## System summary

A SaaS platform serving multiple healthcare provider organizations (tenants) from a shared application and database tier. Each tenant manages its own patient records, appointment scheduling, and clinical workflows, with administrative operations scoped per organization. No tenant should ever be able to read, modify, or infer the existence of another tenant's data.

## Isolation model as designed

```mermaid
flowchart TD
    subgraph Tenant_A["Organization A"]
        UA["Staff user A"]
    end
    subgraph Tenant_B["Organization B"]
        UB["Staff user B"]
    end
    UA --> API["Shared application tier"]
    UB --> API
    API --> DB["Shared database\n(row-level tenant_id column)"]
    API -.->|"should enforce\ntenant_id scoping\non every query"| DB
```

The platform used a shared-database, shared-schema multi-tenancy model with a `tenant_id` column on every tenant-scoped table, rather than database-per-tenant or schema-per-tenant isolation. This is a common and reasonable choice for cost and operational simplicity, but it pushes the entire isolation guarantee onto application-layer discipline: **every query touching tenant-scoped data must filter by the caller's `tenant_id`, with no exceptions.**

## Where the model broke down

The architecture review in this engagement focused on exactly that discipline: whether every data-access path actually enforced tenant scoping, or whether some paths relied on the caller supplying a correct ID, an implicit assumption that held only as long as nobody sent a different one. See [`data-partitioning.md`](data-partitioning.md) for the specific gaps found, and [`../test-matrix/`](../test-matrix/) for how this was tested systematically rather than spot-checked.

## Related documents

- [`data-partitioning.md`](data-partitioning.md): how tenant scoping was (and wasn't) enforced at the query layer.
- [`phi-data-flow.md`](phi-data-flow.md): where protected health information flows across the tenant boundary, including uploads and caching.
