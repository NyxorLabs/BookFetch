import unittest
from scripts.ci_scope import needs_full


class CIScopeTests(unittest.TestCase):
    def test_docs_and_specialized(self):
        for paths in (
            ["README.md", "docs/user-guide.md"],
            ["docs/screenshots/desktop-account.png", "docs/screenshots/README.md"],
            ["catalog/ix-dev/community/bookfetch/app.yaml"],
            ["deploy/examples/opds.yaml", "scripts/check_install_examples.py"],
        ):
            self.assertFalse(needs_full(paths))

    def test_full_and_unknown(self):
        for path in (
            "server/app.py", "server/engine.py", "Dockerfile", ".dockerignore",
            "requirements-server-lock.txt", "compose.yaml", "deploy/truenas.yaml",
            "LICENSE", "NOTICE.md", "AUTHORS.md", "THIRD_PARTY_LICENSES.md",
            "SOURCE-MANIFEST.json", "docs/provenance-snapshots.json",
            "scripts/brand_exceptions.json", "scripts/promote_stable.py",
            "scripts/ci_scope.py", ".github/workflows/server-ci.yml",
            ".github/workflows/stable-latest.yml", "tests/test_server.py",
            "unexpected.file",
        ):
            self.assertTrue(needs_full(["README.md", path]), path)
        self.assertTrue(needs_full([]))


if __name__ == "__main__":
    unittest.main()
