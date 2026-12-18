"""In-memory, JSON-serializable execution traces for agent workflows."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
import json
from typing import Any, Literal

StepStatus = Literal["started", "succeeded", "failed", "skipped"]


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
        """Append a step without retaining raw prompts, outputs, or exception text."""
        if not name.strip():
            raise ValueError("step name must not be empty")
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

    def to_dict(self) -> dict[str, Any]:
        return {"run_id": self.run_id, "created_at": self.created_at,
                "steps": [asdict(step) for step in self.steps]}

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)
