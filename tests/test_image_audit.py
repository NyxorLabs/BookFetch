import unittest
from scripts.image_audit import verify

class ImageAuditTests(unittest.TestCase):
    def setUp(self):
        self.image = "sha256:" + "a" * 64
        self.report = {"SchemaVersion": 2, "ArtifactType": "container_image", "Metadata": {"ImageID": self.image, "OS": {"Family": "debian", "Name": "13"}}, "Results": [{"Class": "os-pkgs", "Type": "debian"}]}

    def test_clean(self):
        self.assertTrue(verify(self.report, self.image))

    def test_severity_gate(self):
        for severity in ("LOW", "MEDIUM", "UNKNOWN", "HIGH", "CRITICAL"):
            with self.subTest(severity=severity):
                self.report["Results"][0]["Vulnerabilities"] = [{"Severity": severity, "VulnerabilityID": "CVE-test", "PkgName": "ffmpeg"}]
                self.assertEqual(verify(self.report, self.image), severity not in ("HIGH", "CRITICAL"))

    def test_wrong_image(self):
        with self.assertRaises(ValueError):
            verify(self.report, "wrong")

    def test_missing_coverage(self):
        self.report["Results"] = []
        with self.assertRaises(ValueError):
            verify(self.report, self.image)

    def test_eol(self):
        self.report["Metadata"]["OS"]["EOSL"] = True
        with self.assertRaises(ValueError):
            verify(self.report, self.image)

    def test_malformed_finding(self):
        self.report["Results"][0]["Vulnerabilities"] = [{"Severity": "HIGH"}]
        with self.assertRaises(ValueError):
            verify(self.report, self.image)
