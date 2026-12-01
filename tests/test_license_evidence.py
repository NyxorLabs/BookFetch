import base64
import copy
from pathlib import Path
import tempfile
import unittest

from scripts import license_evidence as lic


class LicenseEvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.raw = b"example notice\n"
        self.key = lic.digest(self.raw)
        self.ref = {"path": "/example/LICENSE", "sha256": self.key}
        for name in (*lic.PROJECT, lic.MIT):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(self.raw)
        self.inventory = {"python": [{"name": "Example_Pkg", "version": "1"}],
                          "debian": [{"name": "ffmpeg", "version": "2"}]}
        self.evidence = {"schema": 1, "python": [{"name": "example-pkg", "version": "1", "notices": []}],
                         "debian": [{"name": "ffmpeg", "version": "2", "source": "ffmpeg",
                                     "source_version": "2", "notices": [self.ref]}],
                         "project": {name: self.ref for name in (*lic.PROJECT, lic.MIT)},
                         "common": [], "interpreter": [],
                         "blobs": {self.key: base64.b64encode(self.raw).decode()}}

    def verify(self, evidence):
        lic.verify(self.inventory, evidence, self.root)

    def test_exact_coverage_missing_notices_reported(self):
        self.verify(self.evidence)

    def test_wrong_version_and_missing_source_rejected(self):
        for change in ({"version": "3"}, {"source_version": ""}):
            e = copy.deepcopy(self.evidence)
            e["debian"][0].update(change)
            with self.assertRaises(ValueError):
                self.verify(e)

    def test_invalid_hash_rejected(self):
        e = copy.deepcopy(self.evidence)
        e["blobs"][self.key] = base64.b64encode(b"changed").decode()
        with self.assertRaises(ValueError):
            self.verify(e)

    def test_notice_mismatch_rejected(self):
        (self.root / "LICENSE").write_text("different")
        with self.assertRaises(ValueError):
            self.verify(self.evidence)

    def test_notice_path_cannot_escape_allowed_root(self):
        path = self.root / "LICENSE"
        with tempfile.TemporaryDirectory() as other:
            with self.assertRaises(ValueError):
                lic.read_notice(path, {Path(other).resolve()}, {})


if __name__ == "__main__":
    unittest.main()
