# Cross-Tenant Access Matrix: Methodology

## The core technique: two tenants, one test run

Rather than testing tenant A's account in isolation and trusting that the authorization logic generalizes, this assessment provisioned two lab tenants (`tenant_a`, `tenant_b`) with distinct staff accounts and distinct patient records, then, for every clinical and administrative workflow, authenticated as tenant B's staff and attempted to access tenant A's resources by ID.

This is the two-tenant isolation harness pattern automated in [`../tooling/tenant_isolation_harness.py`](../tooling/tenant_isolation_harness.py).

## Why cross-tenant testing catches what single-tenant testing misses

A single-tenant functional test confirms "tenant A's staff can see tenant A's patients." It says nothing about whether tenant B's staff *can't*. Isolation failures are, definitionally, failures that only show up when you have two tenants and deliberately try to cross the boundary between them.

## Coverage

Every workflow in [`cross-tenant-access-matrix.csv`](cross-tenant-access-matrix.csv) was tested as: (a) tenant B against tenant A's resource (expected: deny, the isolation check), and (b) tenant A against tenant A's own resource (expected: allow, a sanity check that the fix didn't over-correct into breaking legitimate access). Both directions matter: an isolation fix that also breaks legitimate same-tenant access isn't a fix, it's a different bug.

## Result

Four of nine cross-tenant combinations were open pre-fix (`observed_pre_fix = allow` where `expected = deny`). All nine matched expectations post-fix, and same-tenant access remained functional throughout.
