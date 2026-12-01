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

    def test_lock_normalization(self):
        self.data["python"].append({"name": "pydantic_core", "version": "2.50.5"})
        lock = inventory.pinned(self.data).replace("pydantic_core", "PYDANTIC.Core")
        inventory.verify_lock(self.data, "\n".join(reversed(lock.splitlines())))

    def test_lock_mismatch(self):
        lock = inventory.pinned(self.data)
        for bad in (lock.replace("Pillow==1.0", "Pillow==2.0"),
                    lock.replace("Pillow==1.0\n", ""),
                    lock + "extra==1.0\n",
                    lock + "pillow==1.0\n",
                    lock + "bad>=1.0\n"):
            with self.subTest(lock=bad), self.assertRaises(ValueError):
                inventory.verify_lock(self.data, bad)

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
