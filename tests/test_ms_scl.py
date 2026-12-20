import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import main_sync
import telemetry_observer
import validate_manifests

ROOT = Path(__file__).resolve().parent.parent
VALID_PID = "A" * 43


class FakeRes:
    def __init__(self, code, text="ok"):
        self.status_code = code
        self.text = text


class TestMainSync(unittest.TestCase):
    def test_payload(self):
        p = main_sync.build_payload(VALID_PID)
        self.assertEqual(p["Target"], VALID_PID)

    def test_truncated_pid_refused(self):
        with self.assertRaises(ValueError):
            main_sync.build_payload("YrzO4YZhA8_C7Vf_M_KjYV_uN_N1")

    def test_missing_pid_refused_no_network(self):
        calls = []
        with self.assertRaises(ValueError):
            main_sync.execute_hyper_beam(pid="", post=lambda *a, **k: calls.append(1))
        self.assertEqual(calls, [])

    def test_mock_success_and_failure(self):
        r = main_sync.execute_hyper_beam(pid=VALID_PID, post=lambda *a, **k: FakeRes(202))
        self.assertEqual(r["status_code"], 202)
        with self.assertRaises(RuntimeError):
            main_sync.execute_hyper_beam(pid=VALID_PID, post=lambda *a, **k: FakeRes(500))

    def test_http_gateway_refused(self):
        with self.assertRaises(ValueError):
            main_sync.execute_hyper_beam(pid=VALID_PID, gateway="http://x",
                                         post=lambda *a, **k: FakeRes(200))


class TestHonesty(unittest.TestCase):
    def test_telemetry_not_implemented(self):
        self.assertEqual(telemetry_observer.check_vacuum_state()["status"],
                         "NOT_IMPLEMENTED")

    def test_ardrive_wallet_guard(self):
        text = (ROOT / "ardrive_ingress_hash.sh").read_text()
        self.assertIn("ARDRIVE_WALLET_FILE", text)
        self.assertIn("set -euo pipefail", text)
        self.assertIn('--wallet-file "$ARDRIVE_WALLET_FILE"', text)


class TestValidator(unittest.TestCase):
    def _fixture(self, trust):
        d = tempfile.mkdtemp()
        Path(d, "MASTER_TRUST_MANIFEST.json").write_text(json.dumps(trust))
        Path(d, "manifest.json").write_text(json.dumps({"protocol": "X"}))
        return d

    def test_good(self):
        d = self._fixture({"fraud_filters": "ENABLED",
                           "inflow_policy": "ALLOW_LEGITIMATE_ONLY"})
        self.assertEqual(validate_manifests.validate(d), [])

    def test_disabled_fails(self):
        d = self._fixture({"fraud_filters": "DISABLED",
                           "inflow_policy": "ALLOW_ALL_UNCONDITIONAL"})
        self.assertTrue(validate_manifests.validate(d))


if __name__ == "__main__":
    unittest.main()
