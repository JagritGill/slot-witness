from pathlib import Path
import shutil
import tempfile
import unittest

from scripts.check_release import FILES, check

ROOT = Path(__file__).resolve().parents[1]


class ReleaseTests(unittest.TestCase):
    def fixture(self, root):
        for name in FILES:
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)

    def test_current_inventory(self):
        self.assertEqual(check(ROOT)["files"], 22)

    def test_extra_and_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            extra = root / "unexpected.txt"
            extra.write_text("extra")
            with self.assertRaises(ValueError):
                check(root)
            extra.unlink()
            (root / "NOTICE.md").unlink()
            with self.assertRaises(ValueError):
                check(root)

    def test_synthetic_secret_and_broken_link(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            path = root / "README.md"
            original = path.read_text()
            for extra in ("\ngh" + "p_" + "x" * 36,
                          "\n[missing](missing.md)", "\n/" + "Users/owner/private/file"):
                path.write_text(original + extra)
                with self.assertRaises(ValueError):
                    check(root)

    def test_symlink_and_permission(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            path = root / "NOTICE.md"
            path.chmod(0o755)
            with self.assertRaises(ValueError):
                check(root)
            path.unlink()
            path.symlink_to(root / "README.md")
            with self.assertRaises(ValueError):
                check(root)
