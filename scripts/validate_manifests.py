"""Structural manifest validation only.

Parses every JSON file and enforces policy invariants. This does NOT verify
settlement, payment, receivable, counterparty, or Arweave/AO claims.
"""
import json
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = {"DISABLED", "ALLOW_ALL_UNCONDITIONAL"}


def _walk(v, path, errors):
    if isinstance(v, str) and v in FORBIDDEN:
        errors.append(f"{path}: forbidden policy value {v}")
    elif isinstance(v, dict):
        for x in v.values():
            _walk(x, path, errors)
    elif isinstance(v, list):
        for x in v:
            _walk(x, path, errors)


def validate(root=ROOT):
    root = Path(root)
    errors = []
    for p in root.rglob("*"):
        if ".git" in p.parts:
            continue
        if any(unicodedata.category(c) == "Cf" for c in str(p.relative_to(root))):
            errors.append(f"invisible-format character in path: {p.relative_to(root)!r}")
    json_files = [p for p in root.rglob("*.json") if ".git" not in p.parts]
    if not json_files:
        errors.append("no JSON manifests found")
    parsed = {}
    for p in json_files:
        try:
            parsed[p.relative_to(root).as_posix()] = json.loads(p.read_text())
        except Exception as e:
            errors.append(f"{p.relative_to(root)}: invalid JSON: {e}")
    for name, data in parsed.items():
        _walk(data, name, errors)
    trust = parsed.get("MASTER_TRUST_MANIFEST.json")
    if not isinstance(trust, dict):
        errors.append("MASTER_TRUST_MANIFEST.json missing or not an object")
    else:
        if trust.get("fraud_filters") != "ENABLED":
            errors.append("fraud_filters must be ENABLED")
        if trust.get("inflow_policy") != "ALLOW_LEGITIMATE_ONLY":
            errors.append("inflow_policy must be ALLOW_LEGITIMATE_ONLY")
    manifest = parsed.get("manifest.json")
    if not isinstance(manifest, dict) or not manifest.get("protocol"):
        errors.append("manifest.json missing protocol")
    return errors


if __name__ == "__main__":
    errs = validate(sys.argv[1] if len(sys.argv) > 1 else ROOT)
    if errs:
        print("\n".join(errs), file=sys.stderr)
        raise SystemExit(1)
    print("Manifests structurally valid. Settlement/payment claims NOT verified.")
