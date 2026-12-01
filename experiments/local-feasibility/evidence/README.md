# December 1, 2026 local feasibility results

The LiteLLM → Ollama interface and Docker verifier worked for one synthetic
Python Coding task. The two fixed models and the whole-task rule all returned
patches. All three passed the Development tests and failed at least one withheld
Acceptance check. The single session ended in about 18 minutes, inside its
150-minute limit. Total API spend was **$0**.

## Fixture and execution

The task asked the model to aggregate signed inventory movements while
preserving first-seen SKU order. An independent review checked the requirements,
the fixture, and the Acceptance checks. In Docker, the frozen starter passed both
Development tests and failed all four Acceptance checks. The reference passed
all six. The model received the task, starter source, and Development tests.
The driver saved each candidate for manual inspection before pytest imported it.
[Fixture validation](fixture-validation.json)

The run used Docker Desktop 4.101.0 on Windows, LiteLLM 1.111.1, and native
Ollama 0.40.19. Docker Desktop's engine stopped responding after the update.
After a graceful restart timed out, a Docker-only forced stop and restart
restored it. The preflight verified read-only mounts, no external network,
non-root execution, and CPU, memory, and process limits. The gateway used
only the cloud-disabled Ollama server over the local Docker-to-host connection.
Both quantized models loaded on the RTX 2080 SUPER with a 4,096-token context.
[Environment and configuration](environment.json)

## Observed runs

| Policy | Model | Development | Acceptance | Input / output tokens | Proposal / verification seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Fixed | Qwen2.5-Coder 3B | 2/2 | 2/4 | 295 / 164 | 116.039 / 3.050 |
| Fixed | Qwen2.5-Coder 7B | 2/2 | 0/4 | 295 / 154 | 9.695 / 3.438 |
| Whole-task rule | Qwen2.5-Coder 3B | 2/2 | 2/4 | 295 / 164 | 7.485 / 2.828 |

- The fixed 3B candidate sorted SKU names alphabetically. This changed the
  expected first-seen order and failed two checks. [Patch](fixed-3b/candidate.patch),
  [calls](fixed-3b/proposal.json), [verification](fixed-3b/verification.json)
- The fixed 7B candidate tried to find each aggregated tuple in the original
  movements. When a net quantity was absent from those movements, the lookup
  raised `ValueError`. [Patch](fixed-7b/candidate.patch),
  [calls](fixed-7b/proposal.json), [verification](fixed-7b/verification.json)
- The whole-task rule picked 3B because both candidates passed the interface
  probe and the task touched one file. It produced the same patch as fixed 3B
  and failed the same checks. [Patch](routed/candidate.patch),
  [calls](routed/proposal.json), [verification](routed/verification.json)

The six calls included one interface probe and one coding request per run.
LiteLLM reported 885 input and 482 output tokens in total. Reasoning and
cached-token counts are unknown. Proposal timings include probe and model
loading where applicable, plus the driver's preflight. The initial 3B probe
took 113.802 seconds. Later probes took 6.502 and 4.687 seconds. The table
records these particular runs under changing model load and host conditions.

The experiment established that this hardware can run the gateway, both
model interfaces, and the isolated verifier. It produced zero verified solves.
A later comparison would need more frozen tasks and repeat runs with comparable
model-load conditions before measuring routing quality or latency differences.
