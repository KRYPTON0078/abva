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
