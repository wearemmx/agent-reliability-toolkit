"""Deterministic checks for common agent-run reliability requirements."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable

from .trace import RunTrace


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    message: str


@dataclass(frozen=True)
class RunReport:
    run_id: str
    passed: bool
    checks: tuple[CheckResult, ...]

    def to_dict(self) -> dict:
        return {
            "run_id": self.run_id,
            "passed": self.passed,
            "checks": [asdict(check) for check in self.checks],
        }


def evaluate_run(
    trace: RunTrace,
    *,
    required_steps: Iterable[str] = (),
    require_terminal_success: bool = True,
    forbid_failed_steps: bool = True,
) -> RunReport:
    """Evaluate explicit deterministic requirements, not answer quality or truthfulness."""
    names = [step.name for step in trace.steps]
    checks: list[CheckResult] = []

    missing = sorted(set(required_steps) - set(names))
    checks.append(
        CheckResult(
            "required_steps_present",
            not missing,
            "All required steps are present."
            if not missing
            else f"Missing steps: {', '.join(missing)}",
        )
    )

    failures = [step.name for step in trace.steps if step.status == "failed"]
    checks.append(
        CheckResult(
            "no_failed_steps",
            not failures or not forbid_failed_steps,
            "No failed steps recorded."
            if not failures
            else f"Failed steps: {', '.join(failures)}",
        )
    )

    lifecycle_issues = trace.lifecycle_issues()
    checks.append(
        CheckResult(
            "step_lifecycle_valid",
            not lifecycle_issues,
            "All started steps were finished."
            if not lifecycle_issues
            else "; ".join(lifecycle_issues),
        )
    )

    terminal_ok = bool(trace.steps) and trace.steps[-1].status == "succeeded"
    checks.append(
        CheckResult(
            "terminal_step_succeeded",
            terminal_ok or not require_terminal_success,
            "Final recorded step succeeded."
            if terminal_ok
            else "Final recorded step is not successful (or the trace is empty).",
        )
    )

    return RunReport(trace.run_id, all(check.passed for check in checks), tuple(checks))
