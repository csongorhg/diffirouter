"""Exercise the check CLI with controlled external tools and real Git diffs."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CheckCommandTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.repo = self.directory / "repository with spaces"
        (self.repo / "scripts").mkdir(parents=True)
        command = ROOT / "scripts/check.py"
        if command.exists():
            shutil.copy(command, self.repo / "scripts/check.py")
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith("GIT_")}
        self.env.pop("PRE_COMMIT_HOME", None)
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        tools = self.directory / "controlled tools"
        tools.mkdir()
        self.log = self.directory / "tools.jsonl"
        self.env["PYTHONPATH"] = str(tools)
        self.env["CHECK_TEST_LOG"] = str(self.log)
        # Substitute external Python tool CLIs, never the runner's internals.
        # Real pre-commit/unittest integration is exercised by the full check run.
        for module in ("pre_commit", "unittest"):
            (tools / f"{module}.py").write_text(
                "import json, os, sys\nfrom pathlib import Path\n"
                "record = dict(tool=Path(__file__).stem, cwd=os.getcwd(), "
                "python=sys.executable, cache=os.environ.get('PRE_COMMIT_HOME'), "
                "utf8=os.environ.get('PYTHONUTF8'), "
                "io=os.environ.get('PYTHONIOENCODING'))\n"
                "with Path(os.environ['CHECK_TEST_LOG']).open('a', encoding='utf-8') as log:\n"
                "    log.write(json.dumps(record) + '\\n')\n"
                "print('café')\n"
                "raise SystemExit(int(os.environ.get('CHECK_FAIL_' + record['tool'], '0')))\n",
                encoding="utf-8",
            )
        self.git("init", "-b", "main")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, env=self.env,
                       check=True, capture_output=True)

    def run_check(self):
        return subprocess.run(
            [sys.executable, str(self.repo / "scripts/check.py")],
            cwd=self.directory, env=self.env, capture_output=True,
            text=True, encoding="utf-8", timeout=60,
        )

    def records(self):
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def test_runs_from_another_directory_and_prepares_portable_environment(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        records = self.records()
        self.assertEqual([record["tool"] for record in records], ["pre_commit", "unittest"])
        for record in records:
            self.assertTrue(Path(record["cwd"]).samefile(self.repo))
            self.assertTrue(Path(record["python"]).samefile(sys.executable))
            self.assertEqual(record["utf8"], "1")
            self.assertEqual(record["io"], "utf-8")
            cache = Path(record["cache"])
            self.assertTrue(cache.samefile(self.repo / ".git/pre-commit-cache"))
            self.assertTrue(cache.is_dir())
        self.assertIn("café", result.stdout)

    def test_preserves_an_explicit_cache_directory(self):
        cache = self.directory / "configured cache"
        self.env["PRE_COMMIT_HOME"] = str(cache)
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(cache.is_dir())
        self.assertTrue(all(Path(record["cache"]).samefile(cache) for record in self.records()))

    def test_stops_at_first_failing_tool_and_returns_its_exit_code(self):
        for tool, code, expected in (
            ("pre_commit", 7, ["pre_commit"]),
            ("unittest", 9, ["pre_commit", "unittest"]),
        ):
            with self.subTest(tool=tool):
                self.log.unlink(missing_ok=True)
                self.env[f"CHECK_FAIL_{tool}"] = str(code)
                result = self.run_check()
                self.env.pop(f"CHECK_FAIL_{tool}")
                self.assertEqual(result.returncode, code, result.stdout + result.stderr)
                self.assertEqual([record["tool"] for record in self.records()], expected)
                self.assertNotIn("Checking Working-tree whitespace", result.stdout)

    def test_checks_unstaged_and_staged_whitespace(self):
        document = self.repo / "example.txt"
        document.write_text("clean\n", encoding="utf-8")
        self.git("add", "example.txt")
        document.write_text("trailing space \n", encoding="utf-8")
        unstaged = self.run_check()
        self.assertNotEqual(unstaged.returncode, 0)
        self.assertIn("trailing whitespace", unstaged.stdout)
        self.assertNotIn("Checking Staged whitespace", unstaged.stdout)
        self.git("add", "example.txt")
        staged = self.run_check()
        self.assertNotEqual(staged.returncode, 0)
        self.assertIn("Checking Staged whitespace", staged.stdout)
        self.assertIn("trailing whitespace", staged.stdout)

    def test_unusable_cache_fails_before_running_tools(self):
        cache = self.directory / "file-not-directory"
        cache.write_text("occupied", encoding="utf-8")
        self.env["PRE_COMMIT_HOME"] = str(cache)
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cannot run checks", result.stderr)
        self.assertFalse(self.log.exists())


if __name__ == "__main__":
    unittest.main()
