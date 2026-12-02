import unittest
from unittest.mock import patch

from scripts.promote_stable import decision, promote, version_tuple


class StablePromotionTests(unittest.TestCase):
    def test_numeric_version_order_and_initial_tag(self):
        self.assertEqual(decision("2.0.0", "a", None, None), "promote")
        self.assertEqual(decision("2.10.0", "a", "2.9.9", "b"), "promote")
        self.assertEqual(decision("2.0.0", "a", "2.0.1", "b"), "skip")
        self.assertEqual(decision("2.0.0", "a", "2.0.0", "a"), "unchanged")
        with self.assertRaises(ValueError):
            decision("2.0.0", "a", "2.0.0", "b")

    def test_prereleases_never_touch_registry(self):
        with patch("scripts.promote_stable.registry_digest") as lookup:
            for version in ("2.1.0-alpha.1", "2.1.0-beta.1", "2.1.0-rc.1"):
                promote(version, "a" * 40)
            lookup.assert_not_called()

    def test_bad_version_and_missing_evidence(self):
        for version in ("latest", "2.1.0-rc.1", "2.1"):
            with self.assertRaises(ValueError):
                version_tuple(version)
        with self.assertRaises(ValueError):
            promote("2.0.0", "a" * 40)

    def test_digest_mismatch_blocks_publication(self):
        with patch("scripts.promote_stable.registry_digest", return_value="sha256:" + "a" * 64), patch("scripts.promote_stable.docker") as cmd:
            with self.assertRaises(ValueError):
                promote("2.0.0", "a" * 40, expected_digest="sha256:" + "b" * 64)
            cmd.assert_not_called()


if __name__ == "__main__":
    unittest.main()
