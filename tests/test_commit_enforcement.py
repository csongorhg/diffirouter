"""Exercise the commit tooling through its command-line and Git interfaces."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / ".opencode/skills/git-commit/scripts/check_commit_msg.py"


class GitSandbox(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.repo = self.directory / "repository"
        self.repo.mkdir()
        # Disposable repositories must not inherit the caller's Git overrides,
        # index/worktree paths, or injected command-line configuration.
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith("GIT_")}
        for key in ("GH_TOKEN", "GITHUB_TOKEN"):
            self.env.pop(key, None)
        self.env.update(
            GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
            GIT_AUTHOR_NAME="Test Developer", GIT_AUTHOR_EMAIL="test@example.com",
            GIT_COMMITTER_NAME="Test Developer", GIT_COMMITTER_EMAIL="test@example.com",
            PRE_COMMIT_HOME=(os.environ.get("PRE_COMMIT_HOME")
                             or str(self.directory / "pre-commit-cache")),
        )
        # Control only the external GitHub HTTP boundary, including in child
        # processes. Production tooling has no test-only API endpoint or bypass.
        api_stub = self.directory / "api_stub"
        api_stub.mkdir()
        (api_stub / "sitecustomize.py").write_text(
            "import io, os, urllib.request, urllib.error\n"
            "def github_response(request, **kwargs):\n"
            "    expected = 'https://api.github.com/repos/csongorhg/diffirouter/issues/27'\n"
            "    code = int(os.environ.get('TEST_GITHUB_STATUS', '200'))\n"
            "    if request.full_url != expected: code = 404\n"
            "    if code != 200:\n"
            "        raise urllib.error.HTTPError(request.full_url, code, 'test response', {}, None)\n"
            "    body = b'{\"number\":27}'\n"
            "    if os.environ.get('TEST_PULL_REQUEST'): body = b'{\"number\":27,\"pull_request\":{}}'\n"
            "    response = io.BytesIO(body)\n"
            "    response.status = 200\n"
            "    return response\n"
            "urllib.request.urlopen = github_response\n",
            encoding="utf-8",
        )
        self.env["PYTHONPATH"] = str(api_stub)
        self.command("git", "init", "-b", "main")
        self.command("git", "remote", "add", "origin",
                     "https://github.com/csongorhg/diffirouter.git")

    def command(self, *args, check=True):
        result = subprocess.run(
            args, cwd=self.repo, env=self.env, capture_output=True,
            text=True, encoding="utf-8", errors="replace", timeout=120,
        )
        if check:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def check_message(self, content):
        message = self.directory / "message.txt"
        message.write_text(content, encoding="utf-8")
        return self.command(sys.executable, str(VALIDATOR), str(message), check=False)


class GitHubValidationTests(GitSandbox):
    def test_existing_issue_and_utf8_message_are_accepted(self):
        result = self.check_message("docs: clarify café setup\n\nRefs: #27\n")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_nonexistent_and_unavailable_issues_are_rejected(self):
        for content in ("chore: example\n", "chore: example\n\nRefs: #999999\n"):
            with self.subTest(content=content):
                self.assertNotEqual(self.check_message(content).returncode, 0)
        self.env["TEST_GITHUB_STATUS"] = "403"
        result = self.check_message("chore: example\n\nRefs: #27\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("HTTP 403", result.stderr)

    def test_subject_and_body_limits_remain_enforced(self):
        for content in ("x" * 73 + "\n\nRefs: #27\n",
                        "chore: example\n\n" + "x" * 81 + "\nRefs: #27\n"):
            with self.subTest(content=content):
                self.assertNotEqual(self.check_message(content).returncode, 0)

    def test_pull_request_does_not_count_as_an_issue(self):
        self.env["TEST_PULL_REQUEST"] = "1"
        result = self.check_message("chore: example\n\nRefs: #27\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("pull request", result.stderr)


class InstalledHookTests(GitSandbox):
    def test_repeatable_install_blocks_invalid_commit_and_accepts_real_issue(self):
        shutil.copy(ROOT / ".pre-commit-config.yaml", self.repo)
        validator = self.repo / VALIDATOR.relative_to(ROOT)
        validator.parent.mkdir(parents=True)
        shutil.copy(VALIDATOR, validator)
        legacy = self.repo / ".git/hooks/commit-msg"
        legacy.write_text(
            "#!/usr/bin/env python\nimport sys\n"
            "print('existing-hook-ran', file=sys.stderr)\n",
            encoding="utf-8",
        )
        legacy.chmod(0o755)
        for _ in range(2):
            self.command(sys.executable, str(ROOT / "scripts/install_commit_hooks.py"))
        self.command("git", "add", ".")
        for message in ("chore: no issue", "chore: no issue\n\nRefs: none"):
            rejected = self.command("git", "commit", "-m", message, check=False)
            self.assertNotEqual(rejected.returncode, 0, rejected.stdout + rejected.stderr)
            self.assertIn("Check commit message format", rejected.stdout + rejected.stderr)
        accepted = self.command("git", "commit", "-m", "chore: valid issue\n\nRefs: #27")
        self.assertIn("existing-hook-ran", accepted.stdout + accepted.stderr)
        count = self.command("git", "rev-list", "--count", "HEAD").stdout.strip()
        self.assertEqual(count, "1")


class CommitRangeTests(GitSandbox):
    def commit(self, message):
        self.command("git", "commit", "--allow-empty", "-m", message)
        return self.command("git", "rev-parse", "HEAD").stdout.strip()

    def check_range(self, base, head):
        return self.command(
            sys.executable, str(ROOT / "scripts/check_commit_range.py"),
            base, head, check=False,
        )

    def test_existing_history_is_excluded_but_every_new_commit_is_checked(self):
        baseline = self.commit("historical message without an issue")
        valid = self.commit("chore: valid issue\n\nRefs: #27")
        result = self.check_range(baseline, valid)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        invalid = self.commit("chore: invalid issue\n\nRefs: none")
        head = self.commit("chore: valid tip\n\nRefs: #27")
        result = self.check_range(valid, head)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(invalid, result.stdout + result.stderr)

    def test_invalid_base_fails_instead_of_silently_skipping_commits(self):
        head = self.commit("chore: valid issue\n\nRefs: #27")
        result = self.check_range("missing-base", head)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cannot read commit range", result.stderr)

    def test_initial_push_checks_root_and_empty_range_is_successful(self):
        root = self.commit("chore: root without issue")
        head = self.commit("chore: valid tip\n\nRefs: #27")
        initial = self.check_range("0" * 40, head)
        self.assertNotEqual(initial.returncode, 0)
        self.assertIn(root, initial.stdout)
        empty = self.check_range(head, head)
        self.assertEqual(empty.returncode, 0, empty.stderr)
        self.assertIn("Checked 0 commit(s)", empty.stdout)

    def test_range_validation_preserves_subject_whitespace(self):
        base = self.commit("chore: valid base\n\nRefs: #27")
        self.command("git", "commit", "--allow-empty", "--cleanup=verbatim",
                     "-m", "   " + "x" * 70 + "\n\nRefs: #27\n")
        result = self.check_range(base, "HEAD")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Subject exceeds 72", result.stderr)


class ValidatorTests(unittest.TestCase):
    def test_explicit_no_issue_marker_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            message = Path(directory) / "message.txt"
            message.write_text("chore: example\n\nRefs: none\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(VALIDATOR), str(message)],
                capture_output=True, text=True, encoding="utf-8",
            )
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("real issue", result.stderr)


if __name__ == "__main__":
    unittest.main()
