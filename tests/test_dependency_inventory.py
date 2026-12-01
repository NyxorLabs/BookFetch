import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("inventory", Path(__file__).resolve().parents[1] / "scripts/dependency_inventory.py")
inventory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inventory)


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.data = {"python": [{"name": n, "version": "1.0"} for n in ("fastapi", "uvicorn", "httpx", "Pillow")]}
        self.report = {"dependencies": [{**p, "vulns": []} for p in self.data["python"]]}

    def test_exact_requirements(self):
        self.assertIn("Pillow==1.0\n", inventory.pinned(self.data))
        self.data["python"][0]["version"] = "1.0\n--index-url malicious"
        with self.assertRaises(ValueError):
            inventory.pinned(self.data)

    def test_audit_full_coverage(self):
        inventory.verify_audit(self.data, self.report)
        self.report["dependencies"].pop()
        with self.assertRaises(ValueError):
            inventory.verify_audit(self.data, self.report)

    def test_vulnerable_or_skipped_packages(self):
        for extra in ({"vulns": [{"id": "test"}]}, {"skip_reason": "not found"}, {"version": "0.9"}):
            self.report["dependencies"][0] = {**self.data["python"][0], "vulns": [], **extra}
            with self.assertRaises(ValueError):
                inventory.verify_audit(self.data, self.report)


if __name__ == "__main__":
    unittest.main()
