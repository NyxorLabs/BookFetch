import unittest

from scripts.public_privacy_review import is_github_noreply


class PrivacyReviewTests(unittest.TestCase):
    def test_service_addresses(self):
        for address in ("noreply@github.com", "123+user@users.noreply.github.com",
                        "NOREPLY@GITHUB.COM", "user@noreply.github.com"):
            self.assertTrue(is_github_noreply(address))

    def test_other_addresses(self):
        for address in ("maintainer@example.org", "user@github.com",
                        "noreply@github.com.example.org"):
            self.assertFalse(is_github_noreply(address))


if __name__ == "__main__":
    unittest.main()
