import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    return subprocess.run([sys.executable, "-B", "-m", "slot_witness", *map(str, args)],
                          cwd=ROOT, capture_output=True, text=True, timeout=10)


class CliTests(unittest.TestCase):
    def rejected(self, raw):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            path.write_bytes(raw)
            result = run(path, "--json")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn("slot-witness:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_text_and_json_actual_entry(self):
        result = run("examples/before.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Assigned: 3/4\nNominal slots: 4", result.stdout)
        self.assertIn("+1 arm: 4 assigned (gain 1)", result.stdout)
        self.assertIn("+1 x86: 3 assigned (gain 0)", result.stdout)
        report = run("examples/before.json", "--json")
        self.assertEqual(report.returncode, 0)
        self.assertEqual(json.loads(report.stdout)["shortage_witness"]["shortage"], 1)

    def test_gate_is_inclusive_and_keeps_report(self):
        for bound, expected in [("0", 1), ("1", 0), ("24", 0)]:
            result = run("examples/before.json", "--json", "--max-unmatched", bound)
            self.assertEqual(result.returncode, expected)
            self.assertEqual(json.loads(result.stdout)["unmatched_count"], 1)
            self.assertEqual(result.stderr, "")
        self.assertEqual(run("examples/after.json", "--max-unmatched", "0").returncode, 0)

    def test_invalid_gate_and_unknown_flags(self):
        for value in ("-1", "25", "1.0", "١", "9" * 5000):
            result = run("examples/empty.json", "--max-unmatched", value)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(run("examples/empty.json", "--unexpected").returncode, 2)

    def test_parser_failures_including_integer_limit(self):
        for raw in (b"", b"\xff", b"\xef\xbb\xbf{}", b"[", b"NaN", b"Infinity",
                    b"1" * 5000, b"[" * 2000 + b"]" * 2000,
                    b'{"resources":[],"requests":[],"requests":[]}'):
            with self.subTest(raw=raw[:20]):
                self.rejected(raw)

    def test_model_failures_through_cli(self):
        for raw in (b"null", b"0", b"[]", b"{}",
                    b'{"resources":[],"requests":[{"id":"q","options":["absent"]}]}'):
            self.rejected(raw)

    def test_byte_boundary(self):
        raw = b'{"resources":[],"requests":[]}'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            path.write_bytes(raw + b" " * (65536 - len(raw)))
            self.assertEqual(run(path).returncode, 0)
        self.rejected(raw + b" " * (65537 - len(raw)))

    def test_nonregular_missing_and_symlink(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            link = root / "link"
            link.symlink_to(ROOT / "examples/empty.json")
            fifo = root / "fifo"
            os.mkfifo(fifo)
            for path in (root / "missing", root, link, fifo):
                result = run(path)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertNotIn("Traceback", result.stderr)

    def test_help(self):
        result = run("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--max-unmatched", result.stdout)
