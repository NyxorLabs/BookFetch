import unittest

from scripts import provenance


class ProvenanceTests(unittest.TestCase):
    def fixture(self):
        a, b, c, d = (x * 40 for x in "abcd")
        trees = {k: {"repository": k, "revision": a, "files": {"old.py": b}}
                 for k in provenance.KEYS}
        trees["current"]["files"] = {"same.py": b, "changed.py": c, "removed.py": d}
        trees["imported"]["files"] = {"same.py": b, "other.py": c}
        manifest = {"source": "imported", "commit": a,
                    "files": {"same.py": b, "moved.py": c, "unknown.py": d}}
        comparison = {"schema": 1, "baseline": a, "clearance": False,
                      "target_files": ["same.py"],
                      "source_files": [{"snapshot": "predecessor1", "path": "old.py"}],
                      "pairs": 1, "matches": []}
        return {"same.py": b, "changed.py": d, "new.py": c}, {"schema": 1, "snapshots": trees}, manifest, comparison

    def test_inventory_and_no_clearance(self):
        report = provenance.build(*self.fixture())
        self.assertFalse(report["public_release_clearance"])
        self.assertEqual(report["summary"]["baseline_status"], {"changed": 1, "new": 1, "unchanged": 1})
        self.assertEqual(report["removed_since_baseline"], ["removed.py"])
        self.assertTrue(all(r["rights_status"] == "pending_manual_review" for r in report["files"]))
        self.assertEqual(report["summary"]["exact_match_counts"]["predecessor1"], 1)

    def test_import_manifest_statuses(self):
        report = provenance.build(*self.fixture())
        self.assertEqual(report["summary"]["import_manifest_status"],
                         {"other_path": 1, "same_path": 1, "not_matched": 1})

    def test_reject_invalid_blob_and_revision(self):
        args = self.fixture()
        args[0]["new.py"] = "invalid"
        with self.assertRaises(ValueError):
            provenance.build(*args)
        args = self.fixture()
        args[2]["commit"] = "f" * 40
        with self.assertRaises(ValueError):
            provenance.build(*args)

    def test_reject_wrong_comparison_scope_or_clearance(self):
        for change in ({"pairs": 2}, {"clearance": True}, {"baseline": "f" * 40}):
            args = self.fixture()
            args[3].update(change)
            with self.assertRaises(ValueError):
                provenance.build(*args)


if __name__ == "__main__":
    unittest.main()
