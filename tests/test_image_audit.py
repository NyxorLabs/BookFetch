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
                self.report["Results"][0]["Vulnerabilities"] = [{"Severity": severity, "VulnerabilityID": "CVE-test", "PkgName": "libxml2"}]
                self.assertEqual(verify(self.report, self.image), severity not in ("HIGH", "CRITICAL"))

    def test_unfixed_debian_internal_only(self):
        for name in ("ffmpeg", "libavcodec61", "libxml2", "openssl", "libsqlite3-0"):
            for severity in ("HIGH", "CRITICAL"):
                for fixed in ("", None):
                    with self.subTest(name=name, severity=severity, fixed=fixed):
                        finding = {"Severity": severity, "VulnerabilityID": "CVE-test", "PkgName": name}
                        if fixed is not None:
                            finding["FixedVersion"] = fixed
                        self.report["Results"][0]["Vulnerabilities"] = [finding]
                        self.assertTrue(verify(self.report, self.image, allow_unfixed_debian=True))
                        self.assertFalse(verify(self.report, self.image))

    def test_fixed_debian_blocks_even_internal(self):
        for severity in ("HIGH", "CRITICAL"):
            self.report["Results"][0]["Vulnerabilities"] = [
                {"Severity": severity, "VulnerabilityID": "CVE-test", "PkgName": "ffmpeg", "FixedVersion": "7.1.6"}]
            self.assertFalse(verify(self.report, self.image, allow_unfixed_debian=True))

    def test_other_ecosystems_not_deferred(self):
        for cls, typ in (("lang-pkgs", "python-pkg"), ("os-pkgs", "ubuntu")):
            self.report["Results"] = [{"Class": "os-pkgs", "Type": "debian"},
                {"Class": cls, "Type": typ, "Vulnerabilities": [
                    {"Severity": "HIGH", "VulnerabilityID": "CVE-test", "PkgName": "ffmpeg"}]}]
            self.assertFalse(verify(self.report, self.image, allow_unfixed_debian=True))

    def test_mixed_fixed_and_unfixed(self):
        self.report["Results"][0]["Vulnerabilities"] = [
            {"Severity": "CRITICAL", "VulnerabilityID": "CVE-unfixed", "PkgName": "libxml2"},
            {"Severity": "HIGH", "VulnerabilityID": "CVE-fixed", "PkgName": "openssl", "FixedVersion": "3.6.1"}]
        self.assertFalse(verify(self.report, self.image, allow_unfixed_debian=True))

    def test_malformed_fixed_version(self):
        self.report["Results"][0]["Vulnerabilities"] = [
            {"Severity": "HIGH", "VulnerabilityID": "CVE-test", "PkgName": "openssl", "FixedVersion": 123}]
        with self.assertRaises(ValueError):
            verify(self.report, self.image, allow_unfixed_debian=True)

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
