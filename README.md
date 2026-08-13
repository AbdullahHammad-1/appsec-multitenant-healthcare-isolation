# Multi-Tenant Healthcare Platform: Isolation Assessment (Redacted)

> Full case study: [abdallah-hammad.com](https://abdallah-hammad.com) - "Isolating Every Tenant"

Frameworks: **OWASP Top 10 (A01: Broken Access Control)** · **HIPAA Security Rule (aligned)**

**[Read the disclaimer first.](DISCLAIMER.md)** Client identity and all identifying detail have been redacted. The demo target and tooling here are lab reproductions, not the client's real system or patient data.

## In one sentence

A shared-database, multi-tenant healthcare SaaS platform enforced tenant isolation inconsistently across direct data access, a subset of newer endpoints, and a caching layer; this repository documents how that was found systematically, with a two-tenant test matrix, and closed at both the application and database layers.

## Outcomes

| Metric | Result |
|---|---|
| High-risk findings | 90% reduced |
| Tenant-isolation weaknesses | 30+ fixed |
| Critical patient-data workflows | 100% secured |
| Recommendations implemented | 50+ |

## What's in this repo

| Path | What it is |
|---|---|
| [`tenant-model/`](tenant-model/) | Isolation architecture, data-partitioning review, and PHI data-flow across the tenant boundary |
| [`test-matrix/`](test-matrix/) | The cross-tenant access matrix: every workflow tested as tenant B against tenant A's resources, plus methodology |
| [`findings/`](findings/) | Three findings: cross-tenant IDOR, missing query scoping, and tenant cache bleed |
| [`tooling/`](tooling/) | A runnable two-tenant isolation harness, a query-scoping linter, and a synthetic demo target |
| [`data-protection/`](data-protection/) | HIPAA technical-safeguard mapping and the audit-logging gap that was closed alongside access control |
| [`remediation/`](remediation/) | The tenant-scoping middleware design and row-level-security defense-in-depth pattern |

## The signature artifact: two-tenant testing

Single-tenant testing cannot find an isolation bug by definition; it has nothing to leak into. This assessment provisioned two lab tenants and tested every clinical and administrative workflow as tenant B against tenant A's resources. See [`test-matrix/methodology.md`](test-matrix/methodology.md) for why this catches what spot-checking misses, and try it yourself:

```bash
cd tooling && pip install -r requirements.txt
python demo_target.py &                                  # pre-fix: expect 5 leaks
python tenant_isolation_harness.py
kill %1

SECURE_MODE=1 python demo_target.py &                     # post-fix: expect 0 leaks
python tenant_isolation_harness.py
kill %1
```

## What I can and can't share

I can share the isolation-testing methodology, the sanitized findings, and tooling that reproduces each vulnerability class against a synthetic two-tenant target. I can't share the client's name, real database schema, or any real patient data.

## License

Code: MIT. Documentation: CC BY 4.0. See [`LICENSE`](LICENSE).
