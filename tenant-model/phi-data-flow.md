# PHI Data Flow Across the Tenant Boundary

*Reconstructed from the architecture review. "PHI" here refers to protected health information in the generic HIPAA sense, not any specific real patient data.*

```mermaid
flowchart LR
    STAFF["Staff user\n(tenant-scoped session)"] --> API["Application tier"]
    API --> DB[("Patient records\nshared DB, tenant_id column")]
    API --> CACHE[("Response cache\nkeyed by resource id")]
    STAFF -->|"uploads"| UPLOAD["File upload service"]
    UPLOAD --> STORE[("Document storage")]
    STORE --> API
```

## Flows reviewed

1. **Direct record access** (staff to patient record): the primary flow tested via the cross-tenant access matrix.
2. **Cached responses**: identified as a distinct flow because the cache sat *between* the application's authorization logic and the client, and a cache key without `tenant_id` effectively bypassed whatever authorization check ran on the original cached request.
3. **File uploads**: clinical document uploads (referrals, records, imaging) went through a separate service; the review checked whether uploaded documents inherited the uploader's tenant scope correctly on retrieval, and whether the upload service itself validated file type and content, independent of the tenant-isolation question. Upload-specific findings are summarized in [`../data-protection/`](../data-protection/) since they map to a HIPAA technical-safeguard area distinct from access control.

## Why this mattered specifically for PHI

Under HIPAA's Security Rule, access controls and audit controls are explicit technical safeguards, not general best practice. A cross-tenant data-isolation flaw in a healthcare platform is not just an access-control bug, it is a live safeguard failure with regulatory exposure for every tenant on the platform simultaneously. See [`../data-protection/hipaa-safeguard-mapping.md`](../data-protection/hipaa-safeguard-mapping.md).
