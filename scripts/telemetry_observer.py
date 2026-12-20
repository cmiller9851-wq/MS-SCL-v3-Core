"""Telemetry observer: NOT IMPLEMENTED.

No SpaceX telemetry source is wired. This stub reports that honestly and
never triggers any ledger release.
"""
import sys


def check_vacuum_state():
    return {"status": "NOT_IMPLEMENTED", "source": None,
            "detail": "No telemetry API is configured; nothing is monitored."}


if __name__ == "__main__":
    print(check_vacuum_state()["detail"])
    sys.exit(2)
