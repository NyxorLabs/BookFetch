import unittest

from scripts.release_version import changed, git_source, read_version


class ReleaseVersionTests(unittest.TestCase):
    def test_new_version(self):
        self.assertTrue(changed('VERSION = "2.0.0-alpha.39"', 'VERSION = "2.0.0-alpha.39.1"'))

    def test_same_version(self):
        self.assertFalse(changed('VERSION = "2.0.0-alpha.39"', '# docs\nVERSION = "2.0.0-alpha.39"\nOTHER = 1'))

    def test_invalid_or_ambiguous(self):
        for source in ('VERSION = "latest"', 'VERSION = "2.0.0"\nVERSION = "3.0.0"', 'VERSION = get_version()', 'OTHER = 1'):
            with self.subTest(source=source), self.assertRaises((ValueError, SyntaxError)):
                read_version(source)

    def test_invalid_revision(self):
        for revision in ('0' * 40, 'HEAD', '--help'):
            with self.subTest(revision=revision), self.assertRaises(ValueError):
                git_source(revision)

    def test_stable_and_prerelease(self):
        for version in ('2.0.0', '2.0.0-alpha.39.1', '2.0.0-alpha.40', '2.0.0-beta.1', '2.0.0-rc.1'):
            self.assertEqual(read_version(f'VERSION = "{version}"'), version)


if __name__ == "__main__":
    unittest.main()
