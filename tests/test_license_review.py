import base64
import hashlib
import unittest

from scripts import license_review as review


class LicenseReviewTests(unittest.TestCase):
    def fixture(self):
        raw = b"Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n\nFiles: *\nLicense: GPL-2+\n"
        key = hashlib.sha256(raw).hexdigest()
        ref = {"path": "/usr/share/doc/example/copyright", "sha256": key}
        inventory = {"python": [{"name": "Example_Pkg", "version": "1", "license_expression": "MIT OR Apache-2.0"}],
                     "ffmpeg_version": "configuration: --enable-gpl --enable-version3",
                     "ffmpeg_license": "GNU General Public License"}
        evidence = {"python": [{"name": "example-pkg", "version": "1", "notices": []}],
                    "debian": [{"name": n, "version": "2", "source": "example", "source_version": "2",
                                "notices": [ref]} for n in ("example", "libexample")],
                    "blobs": {key: base64.b64encode(raw).decode()}}
        return inventory, evidence

    def test_group_source_versions_and_pending_status(self):
        report = review.build(*self.fixture())
        self.assertFalse(report["public_release_clearance"])
        self.assertEqual(len(report["debian_sources"]), 1)
        self.assertEqual(report["debian_sources"][0]["binary_packages"], ["example", "libexample"])
        self.assertEqual(report["debian_sources"][0]["source_archive_status"], "not_verified")
        self.assertTrue(all(r["status"] == "pending_manual_review" for r in report["python"] + report["debian"]))
        self.assertIn("possible_copyleft_or_source_obligations", report["debian"][0]["flags"])

    def test_expression_and_missing_notice(self):
        row = review.build(*self.fixture())["python"][0]
        self.assertEqual(row["license_expression"], "MIT OR Apache-2.0")
        self.assertIn("missing_notice", row["flags"])
        self.assertIn("compound_expression_review", row["flags"])

    def test_dep5_labels_not_guessed(self):
        self.assertIsNone(review.dep5("License: GPL\n"))
        self.assertEqual(review.dep5("Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\nLicense: MIT\nLicense: GPL-2+\n"), ["GPL-2+", "MIT"])

    def test_ffmpeg_flags_exact(self):
        report = review.build(*self.fixture())
        self.assertTrue(report["ffmpeg"]["gpl_enabled"])
        self.assertTrue(report["ffmpeg"]["version3_enabled"])
        self.assertFalse(report["ffmpeg"]["nonfree_enabled"])
        self.assertIn("Public release clearance: false", review.markdown(report))


if __name__ == "__main__":
    unittest.main()
