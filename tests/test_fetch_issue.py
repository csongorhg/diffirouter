"""Exercise the issue snapshot command with local Git and simulated gh responses."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/fetch_issue.py"
REPO = "csongorhg/diffirouter"


class FetchIssueTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True, capture_output=True)
        (self.root / ".gitignore").write_text("/.scratch/\n", encoding="utf-8")
        self.script = self.root / "scripts" / SCRIPT.name
        self.script.parent.mkdir()
        shutil.copyfile(SCRIPT, self.script)

    def fetch(self, responses, output=".scratch/issue reads"):
        real_run = subprocess.run
        commands = []
        stdout_bytes = io.BytesIO()
        stdout = io.TextIOWrapper(stdout_bytes, encoding="cp1252")
        stderr = io.StringIO()
        responses = iter(responses)

        def run_command(command, **kwargs):
            if command[0] == "git":
                return real_run(command, **kwargs)
            self.assertEqual(command[0], "gh")
            commands.append(command)
            code, result, error = next(responses)
            return subprocess.CompletedProcess(command, code, result, error)

        with (
            patch("sys.argv", [str(self.script), "9", "--output", str(output)]),
            patch("subprocess.run", side_effect=run_command),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            with self.assertRaises(SystemExit) as result:
                runpy.run_path(str(self.script), run_name="__main__")
        stdout.flush()
        path = stdout_bytes.getvalue().decode("utf-8").strip()
        return result.exception.code, path, stderr.getvalue(), commands

    def test_saves_metadata_body_and_all_comment_pages(self):
        metadata = {"number": 9, "title": "Feasibility", "state": "CLOSED"}
        body = "# Árvíz\n\nSecond paragraph.\n\n"
        pages = [[{"body": "first"}], [{"body": "second"}]]
        result, output, error, calls = self.fetch([
            (0, json.dumps(metadata), ""),
            (0, json.dumps({"body": body}), ""),
            (0, json.dumps(pages), ""),
        ])

        self.assertEqual(result, 0, error)
        snapshot = Path(output)
        self.assertEqual(snapshot.parent, self.root / ".scratch/issue reads")
        self.assertEqual(json.loads((snapshot / "metadata.json").read_text(encoding="utf-8")), metadata)
        self.assertEqual((snapshot / "body.md").read_bytes(), body.encode("utf-8"))
        self.assertEqual(json.loads((snapshot / "comments.json").read_text(encoding="utf-8")), pages)
        self.assertEqual(calls[0][:7], ["gh", "issue", "view", "9", "--repo", REPO, "--json"])
        self.assertIn("updatedAt", calls[0][-1].split(","))
        self.assertNotIn("body", calls[0][-1].split(","))
        self.assertEqual(calls[1], ["gh", "issue", "view", "9", "--repo", REPO, "--json", "body"])
        self.assertEqual(calls[2], [
            "gh", "api", "--method", "GET", "--paginate", "--slurp",
            f"repos/{REPO}/issues/9/comments?per_page=100",
        ])

    def test_fetch_failures_stop_in_order_without_publishing_a_snapshot(self):
        successes = [
            (0, '{"number":9}', ""),
            (0, '{"body":"body"}', ""),
        ]
        for index, label in enumerate(("Metadata", "Body", "Comments")):
            with self.subTest(stage=label):
                result, output, error, calls = self.fetch([
                    *successes[:index],
                    (1, '[[{"body":"partial page"}]', "HTTP 503\n"),
                ])
                self.assertEqual(result, 1)
                self.assertEqual(output, "")
                self.assertIn(f"{label} fetch failed: HTTP 503", error)
                self.assertEqual(len(calls), index + 1)
                self.assertFalse((self.root / ".scratch").exists())

    def test_returned_path_uses_utf8_with_a_legacy_stdout_encoding(self):
        destination = ".scratch/issue reads 東京"
        result, output, error, _ = self.fetch([
            (0, '{"number":9}', ""),
            (0, '{"body":"body"}', ""),
            (0, "[[]]", ""),
        ], output=destination)
        self.assertEqual(result, 0, error)
        self.assertEqual(Path(output).parent, self.root / destination)
        self.assertTrue(Path(output).is_dir())

    def test_a_failed_refresh_never_returns_an_older_snapshot(self):
        result, output, error, _ = self.fetch([
            (0, '{"number":9}', ""),
            (0, '{"body":null}', ""),
            (0, "[[]]", ""),
        ])
        self.assertEqual(result, 0, error)
        snapshot = Path(output)
        self.assertEqual((snapshot / "body.md").read_bytes(), b"")
        self.assertEqual(json.loads((snapshot / "comments.json").read_text(encoding="utf-8")), [[]])
        result, output, error, _ = self.fetch([(0, "invalid response", "")])
        self.assertEqual(result, 1)
        self.assertEqual(output, "")
        self.assertIn("Metadata fetch returned invalid JSON", error)
        self.assertEqual(list(snapshot.parent.iterdir()), [snapshot])

    def test_rejects_output_outside_excluded_workspace_paths_before_fetch(self):
        for path, diagnostic in (
            ("tracked", "ignored by Git"),
            ("../.scratch/escape", "inside this checkout"),
        ):
            with self.subTest(path=path):
                result, output, error, calls = self.fetch([], output=path)
                self.assertEqual(result, 1)
                self.assertEqual(output, "")
                self.assertIn(diagnostic, error)
                self.assertEqual(calls, [])
