# Local feasibility experiment

[Issue #9](https://github.com/csongorhg/diffirouter/issues/9) uses a single
2–3-hour session to try a synthetic Python Coding task on local hardware.
The driver sends a chat request to LiteLLM. LiteLLM forwards the request to
native Ollama, which loads the model on the host. A separate disposable Docker
workspace runs pytest against the candidate. The model receives the Coding task,
one source file and its Development tests. It can return one replacement for
that source file. Each candidate starts from the same fixture. See
[the session results](evidence/README.md) for the observed evidence.

## Reproduce the setup on Windows

Run these commands from the repository root in PowerShell. Use Linux containers
in Docker Desktop. In a separate PowerShell window, start the experiment's
Ollama instance after installing the CLI.

```powershell
$env:OLLAMA_NO_CLOUD = '1'
$env:OLLAMA_HOST = '127.0.0.1:11435'
$env:OLLAMA_CONTEXT_LENGTH = '4096'
$env:OLLAMA_NUM_PARALLEL = '1'
$env:OLLAMA_MAX_LOADED_MODELS = '1'
ollama serve
```

In the terminal you use to run the experiment, set a single session deadline
before setup and reuse it for all subsequent runs.

```powershell
$deadline = [DateTimeOffset]::UtcNow.AddMinutes(150).ToString('o')
python experiments/local-feasibility/pilot.py setup --ollama-port 11435
```

Setup gives the Docker engine eight seconds to respond. On failure it checks
Docker Desktop status for up to two seconds and exits before model downloads,
image pulls, or builds. If Docker Desktop reports running while the engine is
unresponsive, check the active Docker context or restart Desktop before
retrying.

On success, setup asks the local Ollama server to download the 3B model, builds
the pytest image, and starts the pinned LiteLLM gateway. Use the same
`--ollama-port` for setup and solving so they reach the same cloud-disabled
server. LiteLLM uses two explicit local model aliases and zero retries.
The gateway's keyless mode is for this loopback-published experiment.
Check readiness with
`Invoke-RestMethod http://127.0.0.1:4000/health/liveliness` before solving.

## Verify and run

The published fixture and configuration hashes use LF bytes. A fresh checkout
applies the Git attributes automatically. An existing Windows checkout can
retain CRLF bytes after an update. If `python scripts/check.py` reports a
hash or patch mismatch after that update, run the check in a fresh checkout
to confirm whether the mismatch came from retained line endings.

The driver reserves 13 minutes of the session for starting containers,
completing requests, and running verification. Each invocation writes to a
new output directory.

```powershell
python experiments/local-feasibility/pilot.py validate --output .scratch/pilot-fixture
$validation = '.scratch/pilot-fixture/result.json'
python experiments/local-feasibility/pilot.py solve --deadline $deadline `
  --validation $validation `
  --model coder-3b --ollama-port 11435 --output .scratch/pilot-3b
Get-Content .scratch/pilot-3b/candidate.py.txt
```

Inspect the entire replacement before verification. It should implement the task
as an inventory function without interfering with the test runner. The driver
checks the exact candidate hash from the proposal and requires pytest results for
every expected test before it records a resolved outcome.

```powershell
python experiments/local-feasibility/pilot.py verify --deadline $deadline `
  --validation $validation --proposal .scratch/pilot-3b --output .scratch/pilot-3b-checks
```

If time permits, set `$env:OLLAMA_HOST = '127.0.0.1:11435'` and pull
`qwen2.5-coder:7b` with Ollama. Repeat with `--model coder-7b` and
`--output .scratch/pilot-7b`. To exercise whole-task selection, pass
`--fixed-runs .scratch/pilot-3b/result.json .scratch/pilot-7b/result.json`
in place of `--model` and use a third output directory. The rule selects
the 3B model for this one-file task once both candidate interfaces and
context capacity have been observed on matched runs. Review and verify each
replacement using the same procedure.

Each invocation records timing, model responses and available token counts,
test results, and the fixture hashes. Solves also save a unified patch when
the model supplies a candidate. Acceptance checks and the reference solution
are under `fixture/verifier/`. The solver prompt excludes both. Development and
Acceptance checks run in fresh containers with network access disabled.
The only host bind mount is the disposable fixture copy, mounted read-only.
The containers have a read-only root filesystem, a 16 MiB temporary filesystem,
one CPU, 256 MiB of memory, and a 32-process limit.

When finished, run `docker rm -f diffirouter-pilot-gateway` and stop the
dedicated `ollama serve` process with Ctrl+C.
