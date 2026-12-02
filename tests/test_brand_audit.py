import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.check_brand import audit, MANIFEST, SCREENSHOTS


class BrandAuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.old = "Ya" + "Books"
        self.line = "historical predecessor: " + self.old
        self.name = "README.md"

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8")

    def test_exact_reviewed_line(self):
        self.write(self.name, self.line + "\n")
        errors, count = audit(self.root, [self.name], {self.name: [self.line]})
        self.assertEqual(errors, [])
        self.assertEqual(count, 1)

    def test_new_and_duplicate_references_fail(self):
        self.write(self.name, self.line + "\n" + self.line + "\n" + self.old.upper() + "_DATA\n")
        errors, count = audit(self.root, [self.name], {self.name: [self.line]})
        self.assertEqual(count, 3)
        self.assertEqual(len(errors), 2)

    def test_stale_exception_fails(self):
        self.write(self.name, "BookFetch\n")
        errors, count = audit(self.root, [self.name], {self.name: [self.line]})
        self.assertEqual(count, 0)
        self.assertIn("Stale branding exception", errors[0])

    def test_old_filename_and_ui_identifier_fail(self):
        name = self.old.lower() + ".py"
        self.write(name, "window." + "Ya" + "UI = {}\n")
        errors, _ = audit(self.root, [name], {})
        self.assertEqual(len(errors), 2)

    def test_manifest_not_executable_exception(self):
        self.write(MANIFEST, self.old)
        self.assertEqual(audit(self.root, [MANIFEST], {}), ([], 0))
        with self.assertRaises(ValueError):
            audit(self.root, [MANIFEST], {MANIFEST: [self.old]})

    def test_non_utf8_and_symlink_fail_closed(self):
        (self.root / "binary").write_bytes(b"\xff")
        with self.assertRaises(UnicodeError):
            audit(self.root, ["binary"], {})
        self.write(self.name, "BookFetch")
        (self.root / "link").symlink_to(self.root / self.name)
        with self.assertRaises(ValueError):
            audit(self.root, ["link"], {})


    def test_only_exact_reviewed_screenshot_is_allowed(self):
        name = "docs/screenshots/example.png"
        path = self.root / name
        path.parent.mkdir(parents=True)
        content = b"\x89PNG\r\n\x1a\n" + b"fixture"
        path.write_bytes(content)
        digest = hashlib.sha1(f"blob {len(content)}\0".encode("ascii") + content).hexdigest()
        with patch.dict(SCREENSHOTS, {name: digest}, clear=True):
            self.assertEqual(audit(self.root, [name], {}), ([], 0))
            path.write_bytes(content + b"changed")
            with self.assertRaises(ValueError):
                audit(self.root, [name], {})
        with self.assertRaises(UnicodeError):
            audit(self.root, [name], {})

    def test_screenshot_symlink_is_rejected(self):
        name = "docs/screenshots/example.png"
        self.write("target", "fixture")
        path = self.root / name
        path.parent.mkdir(parents=True)
        path.symlink_to(self.root / "target")
        with patch.dict(SCREENSHOTS, {name: "0" * 40}, clear=True):
            with self.assertRaises(ValueError):
                audit(self.root, [name], {})


if __name__ == "__main__":
    unittest.main()
