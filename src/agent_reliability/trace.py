"""In-memory, JSON-serializable execution traces for agent workflows."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
import json
from typing import Any, Literal

StepStatus = Literal["started", "succeeded", "failed", "skipped"]
_TERMINAL_STATUSES = {"succeeded", "failed", "skipped"}


def _digest(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)
    return sha256(payload.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class StepRecord:
    """A single agent action; payloads are represented by hashes by default."""

    name: str
    status: StepStatus
    started_at: str
    finished_at: str | None = None
    input_digest: str | None = None
    output_digest: str | None = None
    error_type: str | None = None
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class RunTrace:
    """A trace for one logical agent run."""

    run_id: str
    steps: list[StepRecord] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def record(
        self,
        name: str,
        status: StepStatus,
        *,
        input_data: Any = None,
        output_data: Any = None,
        error: BaseException | None = None,
        metadata: dict[str, str] | None = None,
        started_at: datetime | None = None,
        finished_at: datetime | None = None,
    ) -> StepRecord:
        """Append a step record without retaining raw payloads or exception text."""
        if not isinstance(name, str) or not name.strip():
            raise ValueError("step name must not be empty")
        if status not in {"started", "succeeded", "failed", "skipped"}:
            raise ValueError(f"unsupported step status: {status!r}")
        if status == "started" and (output_data is not None or error is not None):
            raise ValueError("started steps cannot include output_data or error")
        if error is not None and status != "failed":
            raise ValueError("error can only be attached to failed steps")
        if error is not None and not isinstance(error, BaseException):
            raise TypeError("error must be an exception instance")
        if metadata is not None:
            if not isinstance(metadata, dict):
                raise TypeError("metadata must be a dict with string keys and values")
            if any(not isinstance(key, str) or not isinstance(value, str) for key, value in metadata.items()):
                raise TypeError("metadata must contain only string keys and values")
        if status == "failed" and error is None:
            error_type = "UnspecifiedError"
        else:
            error_type = type(error).__name__ if error is not None else None
        record = StepRecord(
            name=name,
            status=status,
            started_at=(started_at or datetime.now(timezone.utc)).isoformat(),
            finished_at=(finished_at or datetime.now(timezone.utc)).isoformat()
            if status != "started"
            else None,
            input_digest=_digest(input_data) if input_data is not None else None,
            output_digest=_digest(output_data) if output_data is not None else None,
            error_type=error_type,
            metadata=dict(metadata or {}),
        )
        self.steps.append(record)
        return record

    def _active_starts(self) -> dict[str, StepRecord]:
        active: dict[str, StepRecord] = {}
        for step in self.steps:
            if step.status == "started":
                active[step.name] = step
            elif step.status in _TERMINAL_STATUSES:
                active.pop(step.name, None)
        return active

    def start_step(
        self,
        name: str,
        *,
        input_data: Any = None,
        metadata: dict[str, str] | None = None,
        started_at: datetime | None = None,
    ) -> StepRecord:
        """Start a named step, rejecting a second active instance with the same name."""
        if name in self._active_starts():
            raise ValueError(f"step is already active: {name}")
        return self.record(
            name, "started", input_data=input_data, metadata=metadata, started_at=started_at
        )

    def finish_step(
        self,
        name: str,
        status: Literal["succeeded", "failed", "skipped"],
        *,
        output_data: Any = None,
        error: BaseException | None = None,
        metadata: dict[str, str] | None = None,
        finished_at: datetime | None = None,
    ) -> StepRecord:
        """Finish a previously started step and preserve its original start timestamp."""
        if status not in _TERMINAL_STATUSES:
            raise ValueError("finish status must be succeeded, failed, or skipped")
        start = self._active_starts().get(name)
        if start is None:
            raise ValueError(f"no active step named: {name}")
        original_start = datetime.fromisoformat(start.started_at)
        merged_metadata = dict(start.metadata)
        merged_metadata.update(metadata or {})
        return self.record(
            name,
            status,
            output_data=output_data,
            error=error,
            metadata=merged_metadata,
            started_at=original_start,
            finished_at=finished_at,
        )

    def lifecycle_issues(self) -> tuple[str, ...]:
        """Return duplicate-start and unfinished-step issues without guessing external state."""
        active: dict[str, StepRecord] = {}
        issues: list[str] = []
        for index, step in enumerate(self.steps):
            if step.status == "started":
                if step.name in active:
                    issues.append(
                        f"step {step.name!r} started again before its previous start was finished "
                        f"(record {index})"
                    )
                active[step.name] = step
            elif step.status in _TERMINAL_STATUSES:
                active.pop(step.name, None)
        for name in sorted(active):
            issues.append(f"step {name!r} was started but never finished")
        return tuple(issues)

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "created_at": self.created_at,
            "steps": [asdict(step) for step in self.steps],
        }

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)
