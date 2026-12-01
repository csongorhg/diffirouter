# Local feasibility experiment

[Issue #9](https://github.com/csongorhg/diffirouter/issues/9) uses a single
2–3-hour session to try a synthetic Python Coding task on local hardware.
The driver sends a chat request to LiteLLM. LiteLLM forwards the request to
native Ollama, which loads the model on the host. A separate disposable Docker
workspace runs pytest against the candidate. The model receives the Coding task,
one source file and its Development tests. It can return one replacement for
that source file. Each candidate starts from the same fixture.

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

In the terminal you use to run the experiment:

```powershell
$env:OLLAMA_HOST = '127.0.0.1:11435'
ollama pull qwen2.5-coder:3b
docker build --tag diffirouter-feasibility-tests:9 experiments/local-feasibility/runner
$config = (Resolve-Path experiments/local-feasibility/litellm.yaml).Path
docker run --detach --name diffirouter-pilot-gateway --cap-drop ALL `
  --security-opt no-new-privileges --publish 127.0.0.1:4000:4000 `
  --env OLLAMA_API_BASE=http://host.docker.internal:11435 `
  --env LITELLM_LOCAL_MODEL_COST_MAP=True --env LITELLM_TELEMETRY=False `
  --mount "type=bind,source=$config,target=/config.yaml,readonly" `
  ghcr.io/berriai/litellm:v1.111.1 --config /config.yaml --port 4000
```

The endpoint is configurable via `OLLAMA_API_BASE` on the gateway. Use a
local Ollama server in cloud-disabled mode. The driver also queries that
server over loopback using `--ollama-port`. LiteLLM uses two explicit local
model aliases and zero retries.

## Verify and run

Use one deadline for setup and runs. For a fresh session, set it at the
beginning with `$deadline = [DateTimeOffset]::UtcNow.AddMinutes(150).ToString('o')`.
The driver requires ten minutes of remaining time before it starts a solve.
Each invocation writes to a new output directory.

```powershell
python experiments/local-feasibility/pilot.py validate --output .scratch/pilot-fixture
python experiments/local-feasibility/pilot.py solve --deadline $deadline `
  --model coder-3b --ollama-port 11435 --output .scratch/pilot-3b
```

If time permits, pull `qwen2.5-coder:7b` and repeat with `--model coder-7b` and
`--output .scratch/pilot-7b`. To exercise whole-task selection, pass
`--fixed-runs .scratch/pilot-3b/result.json .scratch/pilot-7b/result.json`
in place of `--model` and use a third output directory. The rule selects
the 3B model for this one-file task once both candidate interfaces and
context capacity have been observed on matched runs.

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
