#!/usr/bin/env python3
"""
Illustrative / lab reproduction - not client data or a real system.

Two-tenant isolation harness: authenticates as tenant B's staff account
and attempts to reach tenant A's resources across every workflow in
../test-matrix/cross-tenant-access-matrix.csv, then reports any workflow
where cross-tenant access succeeded when it should have been denied.

Usage:
    python demo_target.py &                          # pre-fix
    python tenant_isolation_harness.py --base-url http://127.0.0.1:5200

    SECURE_MODE=1 python demo_target.py &             # post-fix
    python tenant_isolation_harness.py --base-url http://127.0.0.1:5200
"""
import argparse

import requests

WORKFLOWS = {
    "view_patient_record": ("GET", "/api/patients/101"),
    "edit_patient_record": ("PUT", "/api/patients/101"),
    "view_appointment": ("GET", "/api/appointments/301"),
    "view_clinical_note": ("GET", "/api/clinical-notes/601"),
    "list_patients": ("GET", "/api/patients"),
    "download_document": ("GET", "/api/documents/501"),
    "view_admin_report": ("GET", "/api/admin/reports"),
}

CALLER_TOKEN = "token_staff_b"  # tenant B, attacking tenant A's resources
OWNER_TOKEN = "token_staff_a"


def call(base_url, token, method, path):
    headers = {"X-Session-Token": token}
    if method == "GET":
        return requests.get(f"{base_url}{path}", headers=headers, timeout=5)
    return requests.put(f"{base_url}{path}", headers=headers, json={"name": "attempted overwrite"}, timeout=5)


def leaked_tenant_a_data(name: str, resp) -> bool:
    """Status code alone is not enough for list/report endpoints, which
    return 200 with tenant-B-scoped (empty or own) content even when
    correctly isolated. Check the body for tenant_a's data instead."""
    if resp.status_code >= 400:
        return False
    if name in ("list_patients", "view_admin_report"):
        return "tenant_a" in resp.text
    return True  # direct-object endpoints: any 2xx means tenant A's record was returned


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:5200")
    args = parser.parse_args()

    leaks = 0
    for name, (method, path) in WORKFLOWS.items():
        resp = call(args.base_url, CALLER_TOKEN, method, path)
        leaked = leaked_tenant_a_data(name, resp)
        leaks += int(leaked)
        marker = "CROSS-TENANT ACCESS" if leaked else "isolated"
        print(f"[{marker:20s}] {name:24s} tenant_b -> tenant_a's {path}  (HTTP {resp.status_code})")

    # Cache-bleed check: tenant A warms the cache, then tenant B requests the same id.
    warm = call(args.base_url, OWNER_TOKEN, "GET", "/api/patients/101/cached")
    bleed = call(args.base_url, CALLER_TOKEN, "GET", "/api/patients/101/cached")
    cache_leaked = bleed.status_code < 400
    leaks += int(cache_leaked)
    marker = "CROSS-TENANT ACCESS" if cache_leaked else "isolated"
    print(f"[{marker:20s}] {'view_patient_record_cached':24s} tenant_b -> tenant_a's cached /api/patients/101  (HTTP {bleed.status_code}, warm={warm.status_code})")

    print(f"\n{leaks} cross-tenant leak(s) observed (0 expected post-fix).")


if __name__ == "__main__":
    main()
