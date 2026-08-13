#!/usr/bin/env python3
"""
Illustrative / lab reproduction - not client data or a real system.

A minimal static-analysis check standing in for the CI rule added after
FIND-02: flags any Python source line that queries a known tenant-scoped
table/dict without an accompanying tenant filter on the same or an
adjacent line.

This is intentionally simple (regex-based, not a real AST-aware linter)
to keep the illustration readable; the real check integrated into the
client's CI used their ORM's query-plan introspection instead.

Usage:
    python query_scoping_linter.py path/to/source_dir
"""
import re
import sys
from pathlib import Path

TENANT_SCOPED_TABLES = {"PATIENTS", "APPOINTMENTS", "DOCUMENTS", "CLINICAL_NOTES"}
ACCESS_PATTERN = re.compile(r"\b(" + "|".join(TENANT_SCOPED_TABLES) + r")\.get\(")
SCOPING_HINT = re.compile(r"tenant_id|scoped_lookup|caller_tenant")


def scan_file(path: Path) -> list[tuple[int, str]]:
    findings = []
    lines = path.read_text().splitlines()
    for i, line in enumerate(lines):
        if not ACCESS_PATTERN.search(line):
            continue
        window = lines[max(0, i - 3): i + 2]
        if not any(SCOPING_HINT.search(w) for w in window):
            findings.append((i + 1, line.strip()))
    return findings


def main():
    if len(sys.argv) != 2:
        print("Usage: query_scoping_linter.py <source_dir>")
        sys.exit(2)

    target_dir = Path(sys.argv[1])
    total = 0
    for path in target_dir.rglob("*.py"):
        for lineno, line in scan_file(path):
            print(f"{path}:{lineno}: possible unscoped access to a tenant-scoped table: {line}")
            total += 1

    print(f"\n{total} possible unscoped access(es) found.")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
