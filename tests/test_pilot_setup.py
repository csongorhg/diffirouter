"""Exercise the pilot setup command with controlled external commands."""

from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch


PILOT_PATH = Path(__file__).resolve().parents[1] / "experiments/local-feasibility/pilot.py"
SPEC = importlib.util.spec_from_file_location("feasibility_pilot", PILOT_PATH)
assert SPEC is not None and SPEC.loader is not None
PILOT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PILOT)


class PilotSetupTests(unittest.TestCase):
    def run_setup(self, run_command):
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch("sys.argv", [str(PILOT_PATH), "setup", "--ollama-port", "11435"]),
            patch("subprocess.run", side_effect=run_command) as commands,
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            result = PILOT.main()
        return result, stderr.getvalue(), commands.call_args_list

    def test_running_desktop_with_unresponsive_engine_stops_setup(self):
        def run_command(command, *, timeout, stdout, **kwargs):
            if command[:2] == ["docker", "version"]:
                raise subprocess.TimeoutExpired(command, timeout)
            self.assertEqual(command[:3], ["docker", "desktop", "status"])
            stdout.write('{"Status":"running"}')
            return subprocess.CompletedProcess(command, 0)

        result, error, calls = self.run_setup(run_command)
        self.assertNotEqual(result, 0)
        self.assertIn("Docker Desktop reports running", error)
        self.assertIn("Docker engine did not respond", error)
        self.assertIn("timed out", error)
        self.assertEqual([call.args[0][:2] for call in calls], [
            ["docker", "version"], ["docker", "desktop"],
        ])
        self.assertLessEqual(sum(call.kwargs["timeout"] for call in calls), 10)

    def test_setup_proceeds_after_linux_engine_responds(self):
        def run_command(command, **kwargs):
            if command[:2] == ["docker", "version"]:
                kwargs["stdout"].write("linux\n")
                kwargs["stderr"].write("Docker CLI warning\n")
            return subprocess.CompletedProcess(command, 0)

        result, error, calls = self.run_setup(run_command)
        self.assertEqual(result, 0, error)
        self.assertEqual([call.args[0][:2] for call in calls], [
            ["docker", "version"], ["ollama", "pull"], ["docker", "build"], ["docker", "run"],
        ])
        self.assertEqual(calls[1].kwargs["env"]["OLLAMA_HOST"], "127.0.0.1:11435")
        self.assertIn("OLLAMA_API_BASE=http://host.docker.internal:11435", calls[-1].args[0])

    def test_windows_engine_stops_before_pulls_or_builds(self):
        def run_command(command, *, stdout, **kwargs):
            stdout.write("windows\n")
            return subprocess.CompletedProcess(command, 0)

        result, error, calls = self.run_setup(run_command)
        self.assertNotEqual(result, 0)
        self.assertIn("Switch to Linux containers", error)
        self.assertEqual([call.args[0][:2] for call in calls], [["docker", "version"]])

    def test_unavailable_desktop_status_preserves_engine_error(self):
        def run_command(command, *, stderr, timeout, **kwargs):
            if command[:2] == ["docker", "version"]:
                stderr.write("error during connect\n")
                return subprocess.CompletedProcess(command, 1)
            raise subprocess.TimeoutExpired(command, timeout)

        result, error, calls = self.run_setup(run_command)
        self.assertNotEqual(result, 0)
        self.assertIn("The Docker engine did not respond", error)
        self.assertIn("error during connect", error)
        self.assertEqual([call.args[0][:2] for call in calls], [
            ["docker", "version"], ["docker", "desktop"],
        ])

    @unittest.skipUnless(sys.platform == "win32", "Windows waits for inherited pipe handles")
    def test_desktop_probe_does_not_wait_for_inherited_output_handles(self):
        run = subprocess.run
        child = """\
import sys, time
from pathlib import Path
marker = Path(sys.argv[1])
marker.touch()
end = time.monotonic() + 10
while marker.exists() and time.monotonic() < end:
    time.sleep(0.05)
"""
        plugin = """\
import subprocess, sys, time
subprocess.Popen([sys.executable, "-c", *sys.argv[1:]])
time.sleep(10)
"""
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "child-running"

            def run_command(command, **kwargs):
                if command[:2] == ["docker", "version"]:
                    return subprocess.CompletedProcess(command, 1)
                self.assertEqual(command[:3], ["docker", "desktop", "status"])
                return run([sys.executable, "-c", plugin, child, str(marker)], **kwargs)

            started = time.monotonic()
            result, error, calls = self.run_setup(run_command)
            self.assertLess(time.monotonic() - started, 6)
            self.assertTrue(marker.exists(), "The plugin's child must hold inherited output handles")
            self.assertNotEqual(result, 0)
            self.assertIn("The Docker engine did not respond", error)
            self.assertEqual(len(calls), 2)
