#!/usr/bin/env python3
"""Deterministic pre-flight guardrail validator for multi-agent inbox entries.

Checks:
1. Filename matches YYYY-MM-DD_HHMM_<agent>_<topic>.md
2. Required metadata fields are present and non-empty
3. No obvious secrets, tokens, or private key blocks are present
"""

from __future__ import annotations

import pathlib
import re
import sys

FILENAME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}_\d{4}_[a-z0-9-]+_[a-z0-9-]+\.md$")
IGNORE_DOCS = {"readme.md", "single-writer-inbox.md", "license.md"}

REQUIRED_FIELDS = [
    re.compile(r"(?im)^-\s*Date\s*:\s*\S+"),
    re.compile(r"(?im)^-\s*Agent\s*:\s*\S+"),
    re.compile(r"(?im)^-\s*Scope\s*:\s*\S+"),
    re.compile(r"(?im)^-\s*Summary\s*:\s*\S+"),
]

SECRET_PATTERNS = [
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{20,}\b")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("Bearer Token", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]{20,}=*")),
    ("Generic Secret Assignment", re.compile(r"(?i)\b(?:api_key|secret_key|password|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{12,}['\"]?")),
]


def validate_file(path: pathlib.Path) -> list[str]:
    errors: list[str] = []
    if not FILENAME_RE.match(path.name):
        errors.append(
            f"invalid filename '{path.name}' (expected YYYY-MM-DD_HHMM_<agent>_<topic>.md)"
        )

    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.strip():
        errors.append("file is empty")
        return errors

    for pattern in REQUIRED_FIELDS:
        if not pattern.search(text):
            errors.append(f"missing required metadata matching: {pattern.pattern}")

    for label, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            errors.append(f"potential secret detected ({label})")

    return errors


def main(argv: list[str]) -> int:
    target_dir = pathlib.Path(argv[1]) if len(argv) > 1 else pathlib.Path(".")
    if not target_dir.is_dir():
        print(f"[ERROR] directory not found: {target_dir}", file=sys.stderr)
        return 2

    files = sorted(
        p for p in target_dir.glob("*.md") if p.name.lower() not in IGNORE_DOCS
    )
    if not files:
        print(f"[WARN] no inbox markdown files found in {target_dir}")
        return 0

    failed = 0
    for f in files:
        errs = validate_file(f)
        if errs:
            failed += 1
            print(f"[FAIL] {f.name}")
            for e in errs:
                print(f"       - {e}")
        else:
            print(f"[PASS] {f.name}")

    if failed:
        print(f"\nGuardrail check failed: {failed}/{len(files)} file(s) rejected.")
        return 1

    print(f"\nAll {len(files)} inbox file(s) passed guardrail checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
