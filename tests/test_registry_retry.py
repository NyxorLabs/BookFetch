import subprocess
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

from scripts import registry_retry as rr

IMAGE = "ghcr.io/nyxorlabs/bookfetch:2.0.4"
IMAGE_ID = "sha256:" + "a" * 64


def result(code=0, stdout="", stderr=""):
    return subprocess.CompletedProcess([], code, stdout, stderr)


class RegistryRetryTests(unittest.TestCase):
    def test_upgrade_payload_has_no_runner_only_import(self):
        source = (Path(__file__).resolve().parents[1] / "scripts" /
                  "smoke_beta_upgrade.py").read_text()
        # Isolated stdin, like docker exec python -, without runner sys.path.
        result = subprocess.run([sys.executable, "-I", "-", "invalid", "2.0.4"],
                                input=source, text=True, capture_output=True,
                                timeout=10)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.strip(), "Unknown phase")

    def test_temporary_errors_retry_and_reuse_stdin(self):
        with patch.object(rr.subprocess, "run", side_effect=[result(1, stderr="EOF"), result(1, stderr="connection reset"), result()]) as run, patch.object(rr.time, "sleep") as sleep:
            rr.run_docker("login", "ghcr.io", stdin="fixture\n")
            self.assertEqual(run.call_count, 3)
            self.assertTrue(all(call.kwargs["input"] == "fixture\n" for call in run.call_args_list))
            self.assertEqual([x.args[0] for x in sleep.call_args_list], [5, 15])

    def test_permanent_and_exhausted(self):
        for error in ("unauthorized", "429 too many requests", "x509 certificate EOF", "manifest unknown"):
            with patch.object(rr.subprocess, "run", return_value=result(1, stderr=error)) as run, patch.object(rr.time, "sleep"):
                with self.assertRaises(RuntimeError):
                    rr.run_docker("pull", IMAGE)
                self.assertEqual(run.call_count, 1)
        with patch.object(rr.subprocess, "run", return_value=result(1, stderr="EOF")) as run, patch.object(rr.time, "sleep"):
            with self.assertRaises(RuntimeError):
                rr.run_docker("pull", IMAGE)
            self.assertEqual(run.call_count, 3)

    def test_missing_is_not_network_error(self):
        for error, expected in (("manifest unknown", False), ("name unknown", False), (f"{IMAGE}: not found", False), ("EOF manifest unknown", None), ("denied manifest unknown", None)):
            with patch.object(rr, "run_docker", return_value=result(1, stderr=error)):
                if expected is None:
                    with self.assertRaises(RuntimeError):
                        rr.exists(IMAGE)
                else:
                    self.assertIs(rr.exists(IMAGE), expected)

    def test_ambiguous_push_inspects_before_retry(self):
        with patch.object(rr, "exists", side_effect=[False, True]) as exists, patch.object(rr, "run_docker", side_effect=[result(stdout=IMAGE_ID), result(1, stderr="EOF")]) as docker, patch.object(rr, "verify") as verify, patch.object(rr.time, "sleep"):
            rr.publish_version(IMAGE, IMAGE_ID)
            self.assertEqual(exists.call_count, 2)
            self.assertEqual(docker.call_count, 2)
            verify.assert_called_once_with(IMAGE, IMAGE_ID)

    def test_existing_tag_not_overwritten(self):
        with patch.object(rr, "exists", return_value=True), patch.object(rr, "run_docker", side_effect=[result(stdout=IMAGE_ID), result(), result(stdout="sha256:" + "b" * 64)]) as docker:
            with self.assertRaises(ValueError):
                rr.publish_version(IMAGE, IMAGE_ID)
            self.assertNotIn("push", [call.args[0] for call in docker.call_args_list])


if __name__ == "__main__":
    unittest.main()
