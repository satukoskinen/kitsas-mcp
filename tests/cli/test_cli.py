"""Run the CLI contract tests against a compiled executable."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class CliTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.cwd = Path(directory.name)
        self.ledger = self.cwd / "example ledger.kitsas"
        self.ledger.write_bytes(b"synthetic test data")

    def invoke(self, *args):
        env = os.environ.copy()
        if os.name == "posix":
            # Qt emits a startup diagnostic for non-UTF-8 locales.
            env["LC_ALL"] = "en_US.UTF-8" if sys.platform == "darwin" else "C.UTF-8"
        result = subprocess.run(
            [self.executable, *args], cwd=self.cwd, env=env,
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(list(self.cwd.iterdir()), [self.ledger])
        self.assertEqual(self.ledger.read_bytes(), b"synthetic test data")
        return result

    def test_version(self):
        result = self.invoke("--version")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertRegex(result.stdout, r"^kitsas-cli \d+\.\d+\.\d+(?:-[-.\w]+)?\n\Z")

    def test_help(self):
        result = self.invoke("--help")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        for text in ("kitsas-cli", "--version", "--help"):
            self.assertIn(text, result.stdout)

    def test_invalid_arguments(self):
        for args in [
            (), ("--unknown-option",), ("--check-sqlite",),
            ("missing.kitsas",), (self.ledger.name,),
            ("--version", self.ledger.name), ("--help", "missing.kitsas"),
            (self.ledger.name, "--version"), ("--help", "--version"),
            ("--version", "--unknown-option"),
        ]:
            with self.subTest(args=args):
                result = self.invoke(*args)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertTrue(result.stderr.strip())


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python3 test_cli.py PATH_TO_KITSAS_CLI")
    CliTest.executable = Path(sys.argv.pop(1)).resolve(strict=True)
    unittest.main()
