"""Timing and detect/repro counters for pipeline runs."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class RunMetrics:
    started_at: float = field(default_factory=time.monotonic)
    triage_ms: float = 0.0
    symbolic_ms: float = 0.0
    rl_ms: float = 0.0
    repro_ms: float = 0.0
    report_ms: float = 0.0
    findings: int = 0
    repro_ok: bool = False
    errors: list[str] = field(default_factory=list)

    def mark(self, phase: str, started: float) -> None:
        elapsed = (time.monotonic() - started) * 1000.0
        attr = f"{phase}_ms"
        if hasattr(self, attr):
            setattr(self, attr, getattr(self, attr) + elapsed)

    def total_ms(self) -> float:
        return (time.monotonic() - self.started_at) * 1000.0

    def as_dict(self) -> dict[str, Any]:
        return {
            "triage_ms": round(self.triage_ms, 2),
            "symbolic_ms": round(self.symbolic_ms, 2),
            "rl_ms": round(self.rl_ms, 2),
            "repro_ms": round(self.repro_ms, 2),
            "report_ms": round(self.report_ms, 2),
            "total_ms": round(self.total_ms(), 2),
            "findings": self.findings,
            "repro_ok": self.repro_ok,
            "errors": list(self.errors),
        }
