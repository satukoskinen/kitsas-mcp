"""Check suite exit status and the three distinct desktop outcomes."""
from contextlib import redirect_stdout
import io
import subprocess
import unittest
from unittest.mock import patch

import run


class RunnerTest(unittest.TestCase):
    def invoke(self, arguments, outcomes):
        output = io.StringIO()
        with redirect_stdout(output), patch.object(run, "run_step", side_effect=outcomes) as step:
            code = run.main(arguments)
        return code, output.getvalue(), [call.args[0] for call in step.call_args_list]

    def test_desktop_skipped_explicitly(self):
        code, output, steps = self.invoke([], [True, True, True])
        self.assertEqual(code, 0)
        self.assertIn("desktop: SKIPPED", output)
        self.assertEqual(steps, ["fixture", "isolation", "cli"])

    def test_requested_desktop_passes(self):
        code, output, steps = self.invoke(["--desktop"], [True, True, True, True])
        self.assertEqual(code, 0)
        self.assertNotIn("SKIPPED", output)
        self.assertEqual(steps[-1], "desktop")

    def test_requested_desktop_failure_fails_suite(self):
        code, output, steps = self.invoke(["--desktop"], [True, True, True, False])
        self.assertEqual(code, 1)
        self.assertIn("suite: FAILED", output)
        self.assertEqual(steps[-1], "desktop")

    def test_other_failure_is_not_hidden_by_desktop_success(self):
        code, output, _ = self.invoke(["--desktop"], [False, True, True, True])
        self.assertEqual(code, 1)
        self.assertIn("suite: FAILED", output)

    def test_step_reports_success_and_failure(self):
        for returncode, expected in [(0, "PASSED"), (1, "FAILED")]:
            with self.subTest(returncode=returncode):
                output = io.StringIO()
                with redirect_stdout(output), patch.object(
                        subprocess, "run", return_value=subprocess.CompletedProcess([], returncode)):
                    passed = run.run_step("desktop", ["bash", "tests/desktop/run.sh"])
                self.assertEqual(passed, returncode == 0)
                self.assertIn(f"desktop: {expected}", output.getvalue())

    def test_missing_command_reports_failure(self):
        output = io.StringIO()
        with redirect_stdout(output), patch.object(subprocess, "run", side_effect=FileNotFoundError("bash")):
            self.assertFalse(run.run_step("desktop", ["bash"]))
        self.assertIn("desktop: FAILED", output.getvalue())


if __name__ == "__main__":
    unittest.main()
