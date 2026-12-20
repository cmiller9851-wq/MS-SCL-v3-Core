"""AO testnet sync client. Fail-closed: no default process ID.

Requires AO_PROCESS_ID (43-char AO id) in the environment. A 2xx response
is reported as an HTTP status only; it does not certify finality, settlement,
or reconciliation.
"""
import os
import re
import sys

GATEWAY = os.environ.get("AO_GATEWAY", "https://mu.ao-testnet.xyz")
_AO_ID = re.compile(r"^[A-Za-z0-9_-]{43}$")


def build_payload(pid):
    if not pid or not _AO_ID.match(pid):
        raise ValueError("AO_PROCESS_ID must be a 43-character AO process id")
    return {
        "Target": pid,
        "Action": "Global-Finality-Sync",
        "Data": "DEBT_RECONCILIATION_ACTIVE",
        "Tags": [
            {"name": "Protocol", "value": "Patriot_v2.1"},
            {"name": "Unity", "value": "1.1"},
        ],
    }


def execute_hyper_beam(pid=None, gateway=None, post=None, timeout=30):
    pid = pid if pid is not None else os.environ.get("AO_PROCESS_ID")
    gateway = gateway or GATEWAY
    if not gateway.startswith("https://"):
        raise ValueError("AO_GATEWAY must be https")
    payload = build_payload(pid)
    if post is None:
        import requests
        post = requests.post
    res = post(gateway, json=payload, timeout=timeout)
    if res.status_code not in (200, 202):
        raise RuntimeError(f"gateway returned HTTP {res.status_code}")
    return {"status_code": res.status_code, "body": res.text[:500]}


if __name__ == "__main__":
    try:
        result = execute_hyper_beam()
    except Exception as e:
        print(f"[!] {e}", file=sys.stderr)
        raise SystemExit(1)
    print(f"[*] Gateway accepted request: HTTP {result['status_code']}")
