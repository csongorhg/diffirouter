"""Verify the frozen local feasibility evidence without executing a candidate."""

import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "experiments/local-feasibility"
FIXTURE = PILOT / "fixture"
EVIDENCE = PILOT / "evidence"
RUNS = {"fixed-3b": 2, "fixed-7b": 4, "routed": 2}


def read_report(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def tracked_fixture_paths() -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "-z", "--", FIXTURE.relative_to(ROOT).as_posix()],
        cwd=ROOT, check=True, capture_output=True, encoding="utf-8",
    )
    return [ROOT / path for path in result.stdout.split("\0") if path]


class PilotEvidenceTests(unittest.TestCase):
    def test_hashed_inputs_are_pinned_to_lf(self):
        paths = tracked_fixture_paths()
        paths.append(PILOT / "litellm.yaml")
        paths.extend(EVIDENCE / run / "candidate.patch" for run in RUNS)
        for path in paths:
            relative = path.relative_to(ROOT).as_posix()
            with self.subTest(path=relative):
                result = subprocess.run(
                    ["git", "check-attr", "eol", "--", relative],
                    cwd=ROOT, check=True, capture_output=True, text=True,
                )
                self.assertEqual(result.stdout.strip(), f"{relative}: eol: lf")

    def test_fixture_and_gateway_config_match_published_hashes(self):
        validation = read_report(EVIDENCE / "fixture-validation.json")
        actual = {
            path.relative_to(FIXTURE).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in tracked_fixture_paths()
        }
        self.assertEqual(actual, validation["fixture_sha256"])

        config = (PILOT / "litellm.yaml").read_bytes()
        environment = read_report(EVIDENCE / "environment.json")
        self.assertEqual(hashlib.sha256(config).hexdigest(), environment["litellm"]["config_sha256"])

    def test_candidate_patches_and_hashes_match_the_saved_responses(self):
        source = (FIXTURE / "start/inventory.py").read_text(encoding="utf-8")
        for run in RUNS:
            with self.subTest(run=run):
                directory = EVIDENCE / run
                proposal = read_report(directory / "proposal.json")
                verification = read_report(directory / "verification.json")
                response = proposal["calls"][-1]["response"].strip()
                fenced = re.fullmatch(r"```(?:python)?\n(.*?)\n```", response, re.DOTALL)
                candidate = (fenced[1] if fenced else response) + "\n"
                digest = hashlib.sha256(candidate.encode("utf-8")).hexdigest()
                self.assertEqual(proposal["candidate_sha256"], digest)
                self.assertEqual(verification["candidate_sha256"], digest)

                patch = "".join(difflib.unified_diff(
                    source.splitlines(keepends=True),
                    candidate.splitlines(keepends=True),
                    fromfile="a/inventory.py",
                    tofile="b/inventory.py",
                ))
                self.assertEqual((directory / "candidate.patch").read_bytes(), patch.encode("utf-8"))

    def assert_pytest_verdict(self, report: dict, tests: int, failures: int):
        self.assertEqual(report["exit_code"], int(failures > 0))
        self.assertEqual(report["counts"], {
            "tests": tests, "failures": failures, "errors": 0, "skipped": 0,
        })

    def test_verdicts_match_the_published_results(self):
        validation = read_report(EVIDENCE / "fixture-validation.json")
        self.assertEqual(validation["outcome"], "fixture_verified")
        self.assert_pytest_verdict(validation["starting_development"], 2, 0)
        self.assert_pytest_verdict(validation["starting_acceptance"], 4, 4)
        self.assert_pytest_verdict(validation["reference"], 6, 0)
        environment = read_report(EVIDENCE / "environment.json")
        self.assertEqual(validation["test_image"], environment["docker"]["test_image_id"])

        for run, acceptance_failures in RUNS.items():
            with self.subTest(run=run):
                directory = EVIDENCE / run
                proposal = read_report(directory / "proposal.json")
                verification = read_report(directory / "verification.json")
                self.assertEqual(proposal["outcome"], "candidate_proposed")
                self.assertEqual(verification["outcome"], "incomplete")
                for report in (proposal, verification):
                    self.assertEqual(report["fixture_sha256"], validation["fixture_sha256"])
                    self.assertEqual(report["test_image"], validation["test_image"])
                self.assert_pytest_verdict(verification["candidate_development"], 2, 0)
                self.assert_pytest_verdict(verification["candidate_acceptance"], 4, acceptance_failures)
