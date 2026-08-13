"""
Illustrative / lab reproduction - not client data or a real system.

Minimal two-tenant Flask demo target reproducing FIND-01 through FIND-03.
Toggle SECURE_MODE to switch between pre-fix and post-fix behavior.

    pip install -r requirements.txt
    SECURE_MODE=0 python demo_target.py   # pre-fix
    SECURE_MODE=1 python demo_target.py   # post-fix
"""
import os

from flask import Flask, jsonify, request

app = Flask(__name__)
SECURE_MODE = os.environ.get("SECURE_MODE", "0") == "1"

PATIENTS = {
    "101": {"id": "101", "tenant_id": "tenant_a", "name": "Patient A1 (synthetic)"},
    "102": {"id": "102", "tenant_id": "tenant_a", "name": "Patient A2 (synthetic)"},
    "201": {"id": "201", "tenant_id": "tenant_b", "name": "Patient B1 (synthetic)"},
}
APPOINTMENTS = {
    "301": {"id": "301", "tenant_id": "tenant_a", "detail": "Appointment A1 (synthetic)"},
    "401": {"id": "401", "tenant_id": "tenant_b", "detail": "Appointment B1 (synthetic)"},
}
DOCUMENTS = {
    "501": {"id": "501", "tenant_id": "tenant_a", "content": "Document A1 (synthetic)"},
}
CLINICAL_NOTES = {
    "601": {"id": "601", "tenant_id": "tenant_a", "note": "Clinical note A1 (synthetic)"},
}

SESSIONS = {
    "token_staff_a": "tenant_a",
    "token_staff_b": "tenant_b",
}

_response_cache: dict[str, dict] = {}


def caller_tenant(req) -> str | None:
    return SESSIONS.get(req.headers.get("X-Session-Token"))


def scoped_lookup(store: dict, record_id: str, tenant: str | None):
    record = store.get(record_id)
    if record is None:
        return None
    if SECURE_MODE and record["tenant_id"] != tenant:
        return None
    return record


@app.get("/api/patients/<pid>")
def get_patient(pid):
    tenant = caller_tenant(request)
    record = scoped_lookup(PATIENTS, pid, tenant)
    if record is None:
        return jsonify(error="not found"), 404
    return jsonify(record)


@app.put("/api/patients/<pid>")
def edit_patient(pid):
    tenant = caller_tenant(request)
    record = scoped_lookup(PATIENTS, pid, tenant)
    if record is None:
        return jsonify(error="not found"), 404
    body = request.get_json(force=True)
    record.update({k: v for k, v in body.items() if k in {"name"}})
    return jsonify(record)


@app.get("/api/appointments/<aid>")
def get_appointment(aid):
    tenant = caller_tenant(request)
    record = scoped_lookup(APPOINTMENTS, aid, tenant)
    if record is None:
        return jsonify(error="not found"), 404
    return jsonify(record)


@app.get("/api/clinical-notes/<nid>")
def get_clinical_note(nid):
    # Always correctly scoped in both modes - included as a negative
    # control so the matrix isn't 100% findings.
    tenant = caller_tenant(request)
    record = CLINICAL_NOTES.get(nid)
    if record is None or record["tenant_id"] != tenant:
        return jsonify(error="not found"), 404
    return jsonify(record)


@app.get("/api/patients")
def list_patients():
    tenant = caller_tenant(request)
    return jsonify([p for p in PATIENTS.values() if p["tenant_id"] == tenant])


@app.get("/api/documents/<did>")
def get_document(did):
    # FIND-02: this endpoint historically bypassed the shared scoping
    # helper. Pre-fix, it does no tenant check at all.
    tenant = caller_tenant(request)
    record = DOCUMENTS.get(did)
    if record is None:
        return jsonify(error="not found"), 404
    if SECURE_MODE and record["tenant_id"] != tenant:
        return jsonify(error="not found"), 404
    return jsonify(record)


@app.get("/api/patients/<pid>/cached")
def get_patient_cached(pid):
    # FIND-03: cache key omits tenant_id pre-fix, so a cached response
    # for one tenant can be served to another tenant requesting the
    # same numeric id.
    tenant = caller_tenant(request)
    cache_key = pid if not SECURE_MODE else f"{tenant}:{pid}"

    if cache_key in _response_cache:
        cached = _response_cache[cache_key]
        if SECURE_MODE and cached["tenant_id"] != tenant:
            return jsonify(error="not found"), 404
        return jsonify(cached)

    record = PATIENTS.get(pid)
    if record is None:
        return jsonify(error="not found"), 404
    if SECURE_MODE and record["tenant_id"] != tenant:
        return jsonify(error="not found"), 404

    _response_cache[cache_key] = record
    return jsonify(record)


@app.get("/api/admin/reports")
def admin_reports():
    tenant = caller_tenant(request)
    if tenant is None:
        return jsonify(error="unauthenticated"), 401
    return jsonify(reports=[f"(lab reproduction) report for {tenant}"])


if __name__ == "__main__":
    app.run(port=5200)
