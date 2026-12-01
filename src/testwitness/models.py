"""Typed data structures for verification evidence."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

Status = Literal["passed", "failed", "skipped", "not_run", "unknown"]


@dataclass(slots=True)
class CheckResult:
    name: str
    status: Status
    command: list[str] = field(default_factory=list)
    exit_code: int | None = None
    duration_seconds: float = 0.0
    output: str = ""
    reason: str | None = None


@dataclass(slots=True)
class ChangedFile:
    path: str
    status: str = "modified"


@dataclass(slots=True)
class VerificationReport:
    schema_version: str = "1.0"
    tool: str = "testwitness"
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    repository: str = "."
    base_ref: str | None = None
    head_ref: str | None = None
    changed_files: list[ChangedFile] = field(default_factory=list)
    checks: list[CheckResult] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    summary: dict[str, int] = field(default_factory=dict)

    def finalize(self) -> None:
        counts = {key: 0 for key in ("passed", "failed", "skipped", "not_run", "unknown")}
        for check in self.checks:
            counts[check.status] += 1
        self.summary = counts

    def to_dict(self) -> dict[str, Any]:
        self.finalize()
        return asdict(self)
