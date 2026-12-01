import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from scripts import release_readiness as rr


class ReleaseReadinessTests(unittest.TestCase):
    def fixture(self):
        image = "sha256:" + "a" * 64
        data = {k: b"evidence\n" for k in rr.REQUIRED}
        data["image-id.txt"] = (image + "\n").encode()
        def put(name, value):
            data[name] = json.dumps(value).encode()
        put("runtime.json", {"python": [{"name": "a"}], "debian": [{"name": "b"}]})
        put("license-evidence.json", {"python": [{}], "debian": [{}], "blobs": {"x": "y"}})
        put("license-review.json", {"public_release_clearance": False,
                                     "python": [{"status": "pending_manual_review"}],
                                     "debian": [{"status": "pending_manual_review"}], "debian_sources": [{}]})
        put("source-provenance.json", {"public_release_clearance": False, "files": [{"rights_status": "pending_manual_review"}]})
        put("image-audit.json", {"SchemaVersion": 2, "ArtifactType": "container_image",
                                 "Metadata": {"ImageID": image},
                                 "Results": [{"Class": "os-pkgs", "Type": "debian", "Vulnerabilities": [{"Severity": "HIGH"}]}]})
        return data

    def test_hashes_coverage_and_no_clearance(self):
        data = self.fixture()
        report = rr.build(data, "b" * 40)
        self.assertFalse(report["public_release_clearance"])
        self.assertEqual(report["image_findings"]["HIGH"], 1)
        self.assertEqual(report["coverage"]["tracked_blobs"], 1)
        self.assertEqual(report["evidence"]["runtime.json"]["sha256"], hashlib.sha256(data["runtime.json"]).hexdigest())
        self.assertTrue(all(g["status"] == "open" for g in report["gates"].values()))
        self.assertIn("Public release: BLOCKED", rr.markdown(report))

    def test_missing_and_empty_evidence(self):
        for value in (None, b""):
            data = self.fixture()
            if value is None:
                del data["runtime.json"]
            else:
                data["runtime.json"] = value
            with self.assertRaises(ValueError):
                rr.build(data, "b" * 40)

    def test_wrong_image_and_revision_rejected(self):
        data = self.fixture()
        data["image-id.txt"] = ("sha256:" + "c" * 64).encode()
        with self.assertRaises(ValueError):
            rr.build(data, "b" * 40)
        with self.assertRaises(ValueError):
            rr.build(self.fixture(), "invalid")

    def test_clearance_claim_and_coverage_rejected(self):
        for change in ({"public_release_clearance": True}, {"python": []}):
            data = self.fixture()
            review = json.loads(data["license-review.json"])
            review.update(change)
            data["license-review.json"] = json.dumps(review).encode()
            with self.assertRaises(ValueError):
                rr.build(data, "b" * 40)

    def test_symlink_evidence_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, value in self.fixture().items():
                (root / name).write_bytes(value)
            self.assertEqual(set(rr.read_inputs(root)), set(rr.REQUIRED))
            (root / "image-id.txt").unlink()
            (root / "image-id.txt").symlink_to(root / "runtime.json")
            with self.assertRaises(ValueError):
                rr.read_inputs(root)


if __name__ == "__main__":
    unittest.main()
