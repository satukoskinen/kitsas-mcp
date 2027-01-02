"""Run synthetic fixture and CLI tests, optionally including the Docker desktop test."""
import argparse
from pathlib import Path
import sqlite3
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def run_step(name, command):
    print(f"{name}: RUNNING", flush=True)
    try:
        result = subprocess.run(command, cwd=ROOT, check=False)
    except OSError as error:
        print(f"{name}: FAILED ({error})", flush=True)
        return False
    passed = result.returncode == 0
    print(f"{name}: {'PASSED' if passed else 'FAILED'}", flush=True)
    return passed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--desktop", action="store_true", help="Run the isolated Docker desktop test")
    parser.add_argument("--cli", type=Path, help="Use an existing CLI executable instead of building with Bash/Qt 6")
    args = parser.parse_args(argv)
    print(f"Python {sys.version.split()[0]}, SQLite {sqlite3.sqlite_version}, {sys.platform}", flush=True)
    python = [sys.executable, "-B"]
    steps = [
        ("fixture", python + [str(ROOT / "tools/test_example.py"), "-v"]),
        ("isolation", python + ["-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"]),
        ("cli", python + [str(ROOT / "tests/cli/test_cli.py"), str(args.cli.resolve()), "-v"]
         if args.cli else ["bash", str(ROOT / "tools/check-qt.sh")]),
    ]
    if args.desktop:
        steps.append(("desktop", ["bash", str(ROOT / "tests/desktop/run.sh")]))
    results = [run_step(name, command) for name, command in steps]
    if not args.desktop:
        print("desktop: SKIPPED (enable with --desktop)", flush=True)
    passed = all(results)
    print(f"suite: {'PASSED' if passed else 'FAILED'}", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
