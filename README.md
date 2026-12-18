# Agent Reliability Toolkit

Framework-agnostic Python primitives for recording AI-agent execution traces and checking explicit run requirements.

> **Status: early prototype (0.1.0).** This project is new and has not yet been independently reviewed or adopted by external users. It is not a security product and does not prove that an agent's answer is factually correct.

## Why

Agent demos often show a final answer but hide whether required actions ran, whether a tool failed, or whether the workflow reached a successful terminal step. This toolkit provides a small deterministic layer for recording execution metadata and checking declared requirements.

## Current features

- Record named agent steps and their status (`started`, `succeeded`, `failed`, `skipped`).
- Store SHA-256 digests of optional inputs and outputs instead of retaining raw payloads.
- Serialize traces as JSON.
- Evaluate required steps, failed steps, and terminal-step success.
- No model, provider, orchestration framework, or network dependency.

## Quick start

```python
from agent_reliability import RunTrace, evaluate_run

trace = RunTrace("demo-001")
trace.record("plan", "succeeded", output_data={"task_count": 2})
trace.record("browser_lookup", "succeeded", metadata={"tool": "browser"})
trace.record("verify", "succeeded")

report = evaluate_run(
    trace,
    required_steps=["plan", "browser_lookup", "verify"],
)

print(report.to_dict())
print(trace.to_json())
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Important limitations

- The library records what the integrating application reports; it cannot independently prove that an external action occurred.
- Digests are not encryption and may reveal equality of repeated values. Do not pass secrets or sensitive personal data unless you have assessed the implications.
- The current trace is in-memory; persistence, distributed coordination, retries, policy engines, and provider adapters are not implemented.
- A passing report means only that the configured deterministic checks passed. It is not a quality, safety, or truthfulness certification.

## Project direction

1. Stable trace schema and event lifecycle.
2. Pluggable evidence adapters for tools and external actions.
3. Evaluation datasets and reproducible agent-run benchmarks.
4. Policy checks for retries, duplicate actions, and approval boundaries.
5. Integrations that remain optional and provider-neutral.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please open an issue before large changes.

## Security

See [SECURITY.md](SECURITY.md). Do not report vulnerabilities in public issues.

## License

Apache-2.0. See [LICENSE](LICENSE).
