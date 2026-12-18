# Agent Reliability Toolkit

Framework-agnostic Python primitives for recording AI-agent execution traces and checking explicit run requirements.

> **Status: early prototype (0.3.0).** This project is new and has not yet been independently reviewed or adopted by external users. It is not a security product and does not prove that an agent's answer is factually correct.

## Why

Agent demos often show a final answer but hide whether required actions ran, whether a tool failed, or whether a workflow left a step unfinished. This toolkit provides a small deterministic layer for recording execution metadata and checking declared requirements.

## Features

- Record named agent steps and their status (`started`, `succeeded`, `failed`, `skipped`).
- Use `start_step()` and `finish_step()` to track a step lifecycle.
- Detect duplicate active starts and steps that were started but never finished.
- Store SHA-256 digests of optional inputs and outputs instead of retaining raw payloads.
- Serialize traces as JSON.
- Evaluate required steps, failed steps, lifecycle validity, and terminal-step success.
- No model, provider, orchestration framework, or runtime network dependency.

## Requirements

- Python 3.10 or newer.
- No runtime third-party dependencies.

## Install from source

The project is not currently published on PyPI. Clone the repository and install the local package:

```bash
git clone https://github.com/wearemmx/agent-reliability-toolkit.git
cd agent-reliability-toolkit
python -m pip install .
```

## Quick start

```python
from agent_reliability import RunTrace, evaluate_run

trace = RunTrace("demo-001")
trace.start_step("plan", input_data={"goal": "summarize"})
trace.finish_step("plan", "succeeded", output_data={"task_count": 2})
trace.start_step("tool_lookup", metadata={"tool": "browser"})
trace.finish_step("tool_lookup", "succeeded")
trace.start_step("verify")
trace.finish_step("verify", "succeeded")

report = evaluate_run(
    trace,
    required_steps=["plan", "tool_lookup", "verify"],
)
print(report.to_dict())
print(trace.to_json())
```

## Run the end-to-end example

The example injects a deterministic local search stub. It makes no network calls; replace the callable with your own tool integration.

```bash
python examples/research_agent.py
```

The workflow records planning, tool execution, and summarization. The integration tests cover both a successful tool call and a simulated tool exception.

## Run tests

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the test suite on Python 3.10–3.13 and builds and smoke-installs the wheel.

## Design boundaries and limitations

- The library records what the integrating application reports; it cannot independently prove that an external action occurred.
- The included search tool is a deterministic test stub, not live search.
- Lifecycle checks validate the sequence of records, not the behavior of the external tool.
- Digests are not encryption and may reveal equality of repeated values. Do not pass secrets or sensitive personal data unless you have assessed the implications.
- Traces are in-memory; persistence, distributed coordination, retries, policy engines, and provider adapters are not implemented.
- A passing report means only that the configured deterministic checks passed. It is not a quality, safety, or truthfulness certification.

## Project history\n\nSee [CHANGELOG.md](CHANGELOG.md) for the version history. Citation metadata is provided in [CITATION.cff](CITATION.cff).\n\n## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please open an issue before large changes.

## Security

See [SECURITY.md](SECURITY.md). Do not report vulnerabilities in public issues.

## License

The repository currently declares Apache-2.0. See [LICENSE](LICENSE). The license text and GitHub's detected license metadata should be reconciled before relying on that declaration.
