import unittest

from scripts.check_history_findings import classify, REVIEWED


class HistoryFindingsTests(unittest.TestCase):
    def finding(self, mode="git"):
        path = "SOURCE-MANIFEST.json"
        return {"File": path if mode == "git" else "/repo/" + path,
                "RuleID": "generic-api-key", "StartLine": 30, "EndLine": 30,
                "Commit": REVIEWED[path][0] if mode == "git" else ""}

    def test_exact_history_and_current(self):
        self.assertEqual(classify("git", [self.finding()]), (1, 0))
        self.assertEqual(classify("dir", [self.finding("dir")],
                                  lambda *a: b"old", lambda *a: b"old"), (1, 0))

    def test_changed_line(self):
        self.assertEqual(classify("dir", [self.finding("dir")],
                                  lambda *a: b"old", lambda *a: b"new"), (0, 1))

    def test_new_rule_line_commit_path_or_duplicate(self):
        for changed in ({"RuleID": "other"}, {"StartLine": 31},
                        {"Commit": "0" * 40}, {"File": "other.json"},
                        {"EndLine": 31}):
            self.assertEqual(classify("git", [{**self.finding(), **changed}]), (0, 1))
        self.assertEqual(classify("git", [self.finding(), self.finding()]), (1, 1))

    def test_reviewed_fixture_relocation(self):
        path = "tests/test_server.py"
        entry = {"File": "/repo/" + path, "RuleID": "generic-api-key",
                 "StartLine": 1650, "EndLine": 1650, "Commit": ""}
        def original(p, commit, line):
            self.assertEqual((p, commit, line), (path, REVIEWED[path][0], 1289))
            return b"fixture"
        def current(p, line):
            self.assertEqual((p, line), (path, 1650))
            return b"fixture"
        self.assertEqual(classify("dir", [entry], original, current), (1, 0))
        self.assertEqual(classify("dir", [entry, entry], original, current), (1, 1))
        self.assertEqual(classify("dir", [entry], original, lambda *a: b"changed"), (0, 1))
        stale = {**entry, "StartLine": 1289, "EndLine": 1289}
        self.assertEqual(classify("dir", [stale], original, current), (0, 1))
        previous_relocation = {**entry, "StartLine": 1440, "EndLine": 1440}
        self.assertEqual(classify("dir", [previous_relocation], original, current), (0, 1))
        self.assertEqual(classify("git", [{**entry, "File": path, "Commit": REVIEWED[path][0]}]), (0, 1))
        historical = {**stale, "File": path, "Commit": REVIEWED[path][0]}
        self.assertEqual(classify("git", [historical]), (1, 0))

    def test_invalid_entries_fail_closed(self):
        self.assertEqual(classify("git", [None, {"File": []}]), (0, 2))
        with self.assertRaises(ValueError):
            classify("git", {})


if __name__ == "__main__":
    unittest.main()
