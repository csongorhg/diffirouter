"""Run issue #9's fixed-fixture pilot. Generated code only runs in Docker."""

import argparse
from datetime import datetime, timezone
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.request import ProxyHandler, Request, build_opener
from uuid import uuid4


PILOT_DIR = Path(__file__).resolve().parent
FIXTURE = PILOT_DIR / "fixture"
TEST_IMAGE = "diffirouter-feasibility-tests:9"
GATEWAY_IMAGE = (
    "ghcr.io/berriai/litellm@sha256:83ead050a8e93842f3468a6cad3c43a0abb267915cdc84a0db8354cfd42dfd7c"
)
MODELS = {"coder-3b": "qwen2.5-coder:3b", "coder-7b": "qwen2.5-coder:7b"}
CONTEXT = 4096
MAX_TOKENS = 512
MEMORY = 256 * 1024 * 1024
SOURCE = "inventory.py"
DEV_TEST = "test_inventory.py"
ACCEPTANCE = "test_acceptance.py"
VERIFY_ISOLATION = """\
import errno
import os
from pathlib import Path
import socket

assert os.geteuid() == 65534
assert {name for _, name in socket.if_nameindex()} == {"lo"}
assert not Path("/var/run/docker.sock").exists()
assert sorted(path.name for path in Path("/workspace").iterdir()) == [
    "inventory.py", "test_inventory.py",
]
cgroup = Path("/sys/fs/cgroup")
if (cgroup / "cgroup.controllers").is_file():
    limits = {"memory.max": "268435456", "pids.max": "32", "cpu.max": "100000 100000"}
    version = 2
else:
    limits = {
        "memory/memory.limit_in_bytes": "268435456", "pids/pids.max": "32",
        "cpu/cpu.cfs_quota_us": "100000", "cpu/cpu.cfs_period_us": "100000",
    }
    version = 1
for filename, expected in limits.items():
    assert (cgroup / filename).read_text().strip() == expected, filename
Path("/tmp/write-probe").touch()
for target in ("/workspace/write-probe", "/write-probe"):
    try:
        Path(target).touch()
    except OSError as error:
        assert error.errno == errno.EROFS, (target, error)
    else:
        raise AssertionError(f"Unexpected writable path: {target}")
print(f"Verified non-root user, loopback-only network, cgroup v{version} limits, and read-only mounts")
"""
RUN_PYTEST = """\
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

with open("/tmp/pytest.log", "w+b") as output:
    try:
        result = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
             "--junitxml=/tmp/pytest.xml",
             *sys.argv[1:]], stdout=output, stderr=subprocess.STDOUT, timeout=15
        )
        exit_code = result.returncode
    except subprocess.TimeoutExpired:
        output.write(b"\\npytest timed out\\n")
        exit_code = 124
    output.seek(0, 2)
    output.seek(max(0, output.tell() - 8192))
    log = output.read().decode("utf-8", errors="replace")

counts = None
xml_path = Path("/tmp/pytest.xml")
if xml_path.is_file():
    suite = ET.parse(xml_path).getroot().find("testsuite")
    counts = {key: int(suite.attrib[key]) for key in ("tests", "failures", "errors", "skipped")}
print(json.dumps({"exit_code": exit_code, "output": log.strip(), "counts": counts}))
"""


def docker_probe(*args: str, timeout: int) -> subprocess.CompletedProcess[str]:
    # A Docker CLI plugin can retain inherited pipes after the CLI times out.
    with (
        tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace") as stdout,
        tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace") as stderr,
    ):
        result = subprocess.run(
            ["docker", *args], stdout=stdout, stderr=stderr, timeout=timeout,
        )
        stdout.seek(0)
        stderr.seek(0)
        return subprocess.CompletedProcess(
            result.args, result.returncode, stdout.read().strip(), stderr.read().strip(),
        )


def docker_desktop_is_running() -> bool:
    try:
        probe = docker_probe("desktop", "status", "--format", "json", timeout=2)
        status = json.loads(probe.stdout) if probe.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return False
    return isinstance(status, dict) and status.get("Status") == "running"


def check_docker_engine() -> None:
    try:
        probe = docker_probe("version", "--format", "{{.Server.Os}}", timeout=8)
    except FileNotFoundError as error:
        raise RuntimeError("Docker CLI was not found on PATH.") from error
    except subprocess.TimeoutExpired:
        detail = "The engine probe timed out after 8 seconds."
    else:
        if probe.returncode == 0 and probe.stdout == "linux":
            return
        if probe.returncode == 0 and probe.stdout == "windows":
            raise RuntimeError("Docker is running Windows containers. Switch to Linux containers and retry.")
        detail = probe.stderr or probe.stdout or "The engine probe returned no server information."

    if docker_desktop_is_running():
        message = "Docker Desktop reports running, but the Docker engine did not respond."
        action = "Check the active Docker context or restart Docker Desktop, then retry."
    else:
        message = "The Docker engine did not respond."
        action = "Start Docker Desktop or check the active Docker context, then retry."
    raise RuntimeError(f"{message} {detail} {action}")


def setup_pilot(ollama_port: int, gateway_port: int) -> int:
    try:
        check_docker_engine()
        print("Docker Linux engine responded. Starting pilot setup.", flush=True)
        subprocess.run(
            ["ollama", "pull", MODELS["coder-3b"]],
            env={**os.environ, "OLLAMA_HOST": f"127.0.0.1:{ollama_port}"},
            check=True,
        )
        subprocess.run(
            ["docker", "build", "--tag", TEST_IMAGE, str(PILOT_DIR / "runner")], check=True,
        )
        subprocess.run(
            [
                "docker", "run", "--detach", "--name", "diffirouter-pilot-gateway",
                "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                "--publish", f"127.0.0.1:{gateway_port}:4000",
                "--env", f"OLLAMA_API_BASE=http://host.docker.internal:{ollama_port}",
                "--env", "LITELLM_LOCAL_MODEL_COST_MAP=True",
                "--env", "LITELLM_TELEMETRY=False",
                "--env", "LITELLM_DANGEROUSLY_PERMIT_WEAK_OR_UNSET_MASTER_KEY=true",
                "--mount", f"type=bind,source={PILOT_DIR / 'litellm.yaml'},target=/config.yaml,readonly",
                GATEWAY_IMAGE, "--config", "/config.yaml", "--port", "4000",
            ],
            check=True,
        )
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"Pilot setup stopped. {error}", file=sys.stderr)
        return 1
    return 0


def docker(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["docker", *args], check=check, capture_output=True,
        encoding="utf-8", errors="replace", timeout=35,
    )


def run_in_workspace(image: str, workspace: Path, code: str, *args: str) -> dict:
    name = f"diffirouter-pilot-{uuid4().hex[:12]}"
    failure = None
    try:
        docker(
            "create", "--name", name, "--network", "none", "--read-only",
            "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
            "--user", "65534:65534", "--cpus", "1", "--pids-limit", "32",
            "--memory", str(MEMORY), "--memory-swap", str(MEMORY),
            "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=16m",
            "--env", "PYTEST_DISABLE_PLUGIN_AUTOLOAD=1",
            "--mount", f"type=bind,source={workspace},target=/workspace,readonly",
            "--workdir", "/workspace", image, "python", "-B", "-c", code, *args,
        )
        container = json.loads(docker("inspect", name).stdout)[0]
        host = container["HostConfig"]
        mounts = container["Mounts"]
        if (
            len(mounts) != 1
            or mounts[0]["Type"] != "bind"
            or mounts[0]["Destination"] != "/workspace"
            or mounts[0]["RW"]
            or host["NetworkMode"] != "none"
            or host["Privileged"]
            or host["CapDrop"] != ["ALL"]
            or host["SecurityOpt"] != ["no-new-privileges"]
            or not host["ReadonlyRootfs"]
            or host["Memory"] != MEMORY
            or host["MemorySwap"] != MEMORY
            or host["NanoCpus"] != 1_000_000_000
            or host["PidsLimit"] != 32
            or container["Config"]["User"] != "65534:65534"
        ):
            raise RuntimeError("Docker did not apply the requested isolation")
        started = time.monotonic()
        result = docker("start", "-a", name, check=False)
        return {
            "exit_code": result.returncode,
            "output": (result.stdout + result.stderr).strip(),
            "seconds": round(time.monotonic() - started, 3),
        }
    except Exception as error:
        failure = error
        raise
    finally:
        try:
            removed = docker("rm", "-f", name, check=False)
            if removed.returncode and "No such container" not in removed.stderr:
                raise RuntimeError(removed.stderr.strip())
        except (OSError, RuntimeError, subprocess.SubprocessError) as error:
            detail = f"Could not remove Docker container {name}: {error}"
            if failure is not None:
                failure.add_note(detail)
            else:
                raise RuntimeError(detail) from error


def pytest_in_workspace(image: str, workspace: Path, *tests: str) -> dict:
    result = run_in_workspace(image, workspace, RUN_PYTEST, *tests)
    if result["exit_code"] != 0:
        raise RuntimeError(f"Pytest launcher failed: {result['output']}")
    return {"seconds": result["seconds"], **json.loads(result["output"])}


def call_local(port: int, path: str, payload: dict | None = None) -> dict:
    request = Request(
        f"http://127.0.0.1:{port}{path}",
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Content-Type": "application/json"},
    )
    timeout = 125 if payload is not None else 5
    with build_opener(ProxyHandler({})).open(request, timeout=timeout) as response:
        return json.load(response)


def completion(port: int, model: str, prompt: str, calls: list[dict]) -> str:
    record = {"model": model, "usage": None}
    calls.append(record)
    started = time.monotonic()
    try:
        response = call_local(port, "/v1/chat/completions", {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
            "max_tokens": MAX_TOKENS,
        })
        record["usage"] = response.get("usage")
        record["reported_model"] = response.get("model")
        choice = response["choices"][0]
        record["finish_reason"] = choice.get("finish_reason")
        content = choice["message"]["content"]
        if choice.get("finish_reason") != "stop" or not isinstance(content, str):
            raise ValueError("Completion did not return a finished text response")
        record["response"] = content
        return content
    except Exception as error:
        record["error"] = str(error)
        raise
    finally:
        record["seconds"] = round(time.monotonic() - started, 3)


def verify_fixture(image: str, workspace: Path, report: dict) -> None:
    report["starting_development"] = pytest_in_workspace(image, workspace, DEV_TEST)
    shutil.copyfile(FIXTURE / "verifier" / ACCEPTANCE, workspace / ACCEPTANCE)
    report["starting_acceptance"] = pytest_in_workspace(image, workspace, ACCEPTANCE)
    shutil.copyfile(FIXTURE / "verifier" / "reference.py", workspace / SOURCE)
    report["reference"] = pytest_in_workspace(image, workspace, DEV_TEST, ACCEPTANCE)
    if not (
        tests_match(report["starting_development"], 2)
        and tests_match(report["starting_acceptance"], 4, failures=4)
        and tests_match(report["reference"], 6)
    ):
        raise RuntimeError("Expected 2 starting Development passes, 4 Acceptance failures, and 6 reference passes")


def tests_match(result: dict, tests: int, failures: int = 0) -> bool:
    return result["exit_code"] == int(failures > 0) and result["counts"] == {
        "tests": tests, "failures": failures, "errors": 0, "skipped": 0,
    }


def verify_matching_fixture(path: Path, report: dict) -> None:
    validation = json.loads(path.read_text(encoding="utf-8"))
    if (
        validation["outcome"] != "fixture_verified"
        or validation["fixture_sha256"] != report["fixture_sha256"]
        or validation["test_image"] != report["test_image"]
    ):
        raise RuntimeError("Requires a verified report for this fixture and test image")


def solve(args: argparse.Namespace, image: str, workspace: Path, report: dict) -> None:
    # Reserve time for the maximum gateway requests and Docker lifecycle calls.
    if (args.deadline - datetime.now(timezone.utc)).total_seconds() < 600:
        raise RuntimeError("Insufficient time before the experiment deadline")
    ollama_version = call_local(args.ollama_port, "/api/version")
    tags = call_local(args.ollama_port, "/api/tags")["models"]
    installed = {entry["name"]: entry for entry in tags}
    report["ollama_version"] = ollama_version["version"]
    model = args.model
    if model is None:
        eligible = set()
        for path in args.fixed_runs:
            baseline = json.loads(path.read_text(encoding="utf-8"))
            alias = baseline["selected_model"]
            if (
                alias in MODELS
                and baseline["selection"] == "fixed"
                and baseline["fixture_sha256"] == report["fixture_sha256"]
                and baseline["test_image"] == image
                and baseline["ollama_version"] == report["ollama_version"]
                and baseline["model_details"]["digest"] == installed[MODELS[alias]]["digest"]
                and baseline["loaded_model"]["context_length"] >= CONTEXT
                and baseline["calls"][0]["response"].strip().upper() == "READY"
            ):
                eligible.add(alias)
        if eligible != MODELS.keys():
            raise RuntimeError("The rule requires both fixed candidates to pass the interface probe")
        model = "coder-3b"
        report["selection"] = "rule"
        report["selection_reason"] = "one source file and both candidates eligible; choose 3B"
    else:
        report["selection"] = "fixed"
        report["selection_reason"] = "fixed candidate selected before solving"
    report["selected_model"] = model
    provider_model = MODELS[model]
    if provider_model not in installed:
        raise RuntimeError("The required local model weights are missing")
    report["model_details"] = installed[provider_model]
    deployments = call_local(args.gateway_port, "/model/info")["data"]
    expected_deployment = f"ollama_chat/{provider_model}"
    if not any(
        entry["model_name"] == model and entry["litellm_params"]["model"] == expected_deployment
        for entry in deployments
    ):
        raise RuntimeError(f"LiteLLM is missing the expected deployment for {model}")
    report["gateway_deployment"] = expected_deployment

    calls = report["calls"]
    gateway = args.gateway_port
    probe = completion(gateway, model, "Reply with only the word READY.", calls)
    if probe.strip().upper() != "READY":
        raise RuntimeError(f"Unexpected model interface probe response: {probe!r}")
    running = call_local(args.ollama_port, "/api/ps")["models"]
    loaded = next((entry for entry in running if entry["name"] == provider_model), None)
    report["loaded_model"] = loaded
    if not loaded or (loaded.get("context_length") or 0) < CONTEXT:
        raise RuntimeError("Could not verify at least 4096 tokens of loaded local context")

    task = (FIXTURE / "task.md").read_text(encoding="utf-8")
    source = (workspace / SOURCE).read_text(encoding="utf-8")
    tests = (workspace / DEV_TEST).read_text(encoding="utf-8")
    prompt = (
        f"{task}\nReturn the full replacement for {SOURCE} only. "
        "Use Python source and no explanation.\n\n"
        f"Current {SOURCE}:\n```python\n{source}```\n\n"
        f"Visible {DEV_TEST}:\n```python\n{tests}```\n"
    )
    report["prompt"] = prompt
    candidate = completion(gateway, model, prompt, calls).strip()
    fenced = re.fullmatch(r"```(?:python)?\n(.*?)\n```", candidate, re.DOTALL)
    if fenced:
        candidate = fenced[1]
    if not candidate or len(candidate.encode()) > 8192:
        raise ValueError("Expected a nonempty replacement of at most 8 KiB")
    candidate += "\n"
    patch = "".join(difflib.unified_diff(
        source.splitlines(keepends=True), candidate.splitlines(keepends=True),
        fromfile=f"a/{SOURCE}", tofile=f"b/{SOURCE}",
    ))
    (args.output / "candidate.patch").write_text(patch, encoding="utf-8", newline="\n")
    candidate_bytes = candidate.encode("utf-8")
    (args.output / "candidate.py.txt").write_bytes(candidate_bytes)
    report["candidate_sha256"] = hashlib.sha256(candidate_bytes).hexdigest()
    report["outcome"] = "candidate_proposed"


def verify_candidate(args: argparse.Namespace, image: str, workspace: Path, report: dict) -> None:
    proposal = json.loads((args.proposal / "result.json").read_text(encoding="utf-8"))
    candidate = (args.proposal / "candidate.py.txt").read_bytes()
    report["candidate_sha256"] = hashlib.sha256(candidate).hexdigest()
    if (
        proposal["outcome"] != "candidate_proposed"
        or proposal["fixture_sha256"] != report["fixture_sha256"]
        or proposal["test_image"] != image
        or proposal["candidate_sha256"] != report["candidate_sha256"]
    ):
        raise RuntimeError("Proposal must match the candidate, fixture and test image")
    (workspace / SOURCE).write_bytes(candidate)
    report["candidate_development"] = pytest_in_workspace(image, workspace, DEV_TEST)
    shutil.copyfile(FIXTURE / "verifier" / ACCEPTANCE, workspace / ACCEPTANCE)
    (workspace / ACCEPTANCE).chmod(0o644)
    report["candidate_acceptance"] = pytest_in_workspace(image, workspace, ACCEPTANCE)
    report["outcome"] = "resolved" if (
        tests_match(report["candidate_development"], 2)
        and tests_match(report["candidate_acceptance"], 4)
    ) else "incomplete"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("setup", "validate", "solve", "verify"))
    parser.add_argument("--output", type=Path, help="Required for validate, solve, and verify")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--model", choices=MODELS, help="Run one fixed candidate")
    selection.add_argument("--fixed-runs", nargs=2, type=Path, metavar="RESULT",
                           help="Use two fixed run reports for the one-file routing rule")
    parser.add_argument("--gateway-port", type=int, default=4000)
    parser.add_argument("--ollama-port", type=int, default=11434)
    parser.add_argument("--validation", type=Path, help="Matched fixture-validation result.json")
    parser.add_argument("--proposal", type=Path, help="Directory holding a reviewed solve proposal")
    parser.add_argument("--deadline", type=datetime.fromisoformat, help="Timebox end, with UTC offset")
    args = parser.parse_args()
    if args.mode == "setup":
        return setup_pilot(args.ollama_port, args.gateway_port)
    if args.output is None:
        parser.error(f"{args.mode} requires --output")
    if args.mode != "validate":
        if args.deadline is None or args.deadline.utcoffset() is None:
            parser.error("solve and verify require --deadline with a UTC offset")
        if args.validation is None:
            parser.error("solve and verify require --validation")
    if args.mode == "solve" and args.model is None and args.fixed_runs is None:
        parser.error("solve requires either --model or --fixed-runs")
    if args.mode == "verify" and args.proposal is None:
        parser.error("verify requires --proposal after candidate review")
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    report = {
        "mode": args.mode,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "deadline": args.deadline.isoformat() if args.deadline else None,
        "api_spend_usd": 0,
        "calls": [],
        "outcome": "incomplete",
        "fixture_sha256": {
            path.relative_to(FIXTURE).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(FIXTURE.rglob("*")) if path.is_file()
        },
    }
    try:
        image = docker("image", "inspect", "--format", "{{.Id}}", TEST_IMAGE).stdout.strip()
        report["test_image"] = image
        if args.mode != "validate":
            verify_matching_fixture(args.validation, report)
            if (args.deadline - datetime.now(timezone.utc)).total_seconds() < 780:
                raise RuntimeError("Insufficient time before the experiment deadline")
        with tempfile.TemporaryDirectory(dir=args.output, prefix="workspace-") as directory:
            workspace = Path(directory)
            workspace.chmod(0o755)
            for name in (SOURCE, DEV_TEST):
                shutil.copyfile(FIXTURE / "start" / name, workspace / name)
                (workspace / name).chmod(0o644)
            report["isolation"] = run_in_workspace(image, workspace, VERIFY_ISOLATION)
            if report["isolation"]["exit_code"] != 0:
                raise RuntimeError("Docker isolation preflight failed")
            if args.mode == "validate":
                verify_fixture(image, workspace, report)
                report["outcome"] = "fixture_verified"
            elif args.mode == "solve":
                report["gateway_url"] = f"http://127.0.0.1:{args.gateway_port}"
                report["ollama_url"] = f"http://127.0.0.1:{args.ollama_port}"
                solve(args, image, workspace, report)
            else:
                verify_candidate(args, image, workspace, report)
    except (OSError, RuntimeError, subprocess.SubprocessError, ValueError, KeyError) as error:
        report["error"] = str(error)
        if getattr(error, "__notes__", None):
            report["error_details"] = error.__notes__
        if isinstance(error, subprocess.CalledProcessError):
            report["docker_stderr"] = error.stderr
    finally:
        report["seconds"] = round(time.monotonic() - started, 3)
        result_path = args.output / "result.json"
        result_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"{report['outcome']}: {result_path}")
    return 0 if report["outcome"] in ("resolved", "fixture_verified", "candidate_proposed") else 1


if __name__ == "__main__":
    raise SystemExit(main())
