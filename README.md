# Agent Reliability Toolkit

Framework-agnostic Python primitives for recording AI-agent execution traces and checking explicit run requirements.

> **Status: early prototype (0.2.0).** This project is new and has not yet been independently reviewed or adopted by external users. It is not a security product and does not prove that an agent's answer is factually correct.

## Why

Agent demos often show a final answer but hide whether required actions ran, whether a tool failed, or whether a workflow left a step unfinished. This toolkit provides a small deterministic layer for recording execution metadata and checking declared requirements.

## Features

- Record named agent steps and their status (`started`, `succeeded`, `failed`, `skipped`).
- Use `start_step()` and `finish_step()` to track a step lifecycle.
- Detect duplicate active starts and steps that were started but never finished.
- Store SHA-256 digests of optional inputs and outputs instead of retaining raw payloads.
- Serialize traces as JSON.
- Evaluate required steps, failed steps, lifecycle validity, and terminal-step success.
- No model, provider, orchestration framework, or network dependency.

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

For compatibility, `record(name, "succeeded")` remains supported for integrations that already report completed steps as a single record.

## Run tests

```bash
python -m unittest discover -s tests -v
```

The GitHub Actions workflow runs this test suite on Python 3.10–3.13 for pushes and pull requests.

## Important limitations

- The library records what the integrating application reports; it cannot independently prove that an external action occurred.
- Lifecycle checks validate the sequence of records, not the behavior of the external tool.
- Digests are not encryption and may reveal equality of repeated values. Do not pass secrets or sensitive personal data unless you have assessed the implications.
- Traces are in-memory; persistence, distributed coordination, retries, policy engines, and provider adapters are not implemented.
- A passing report means only that the configured deterministic checks passed. It is not a quality, safety, or truthfulness certification.

## Project direction

1. Stable trace schema and event lifecycle.
2. Pluggable evidence adapters for tools and external actions.
3. Evaluation datasets and reproducible agent-run benchmarks.
4. Policy checks for retries, duplicate actions, and approval boundaries.
5. Optional integrations that remain provider-neutral.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please open an issue before large changes.

## Security

See [SECURITY.md](SECURITY.md). Do not report vulnerabilities in public issues.

## License

Apache-2.0. See [LICENSE](LICENSE).
