"""Challenge-tuned symbolic exploration budgets and stdin sizes."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ExplorePreset:
    name: str
    max_steps: int = 50_000
    timeout_sec: int = 120
    stdin_size: int = 256
    prefer_printable: bool = True
    notes: str = ""


DEFAULT = ExplorePreset(name="default")

