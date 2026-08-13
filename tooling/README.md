# Tooling

Illustrative / lab reproduction. Both tools work against [`demo_target.py`](demo_target.py), a synthetic two-tenant Flask app reproducing FIND-01 through FIND-03.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Run the demo target

```bash
python demo_target.py            # pre-fix behavior
SECURE_MODE=1 python demo_target.py   # post-fix behavior
```

## Tools

| Script | Purpose | Maps to |
|---|---|---|
| `tenant_isolation_harness.py` | Authenticates as tenant B and attempts every workflow in the access matrix against tenant A's resources | [`../test-matrix/`](../test-matrix/), FIND-01, FIND-03 |
| `query_scoping_linter.py` | Flags source lines that access a tenant-scoped table without a nearby tenant filter | FIND-02 |

Run the linter against this repo's own demo target as a self-test:

```bash
python query_scoping_linter.py .
```
