"""Comparative educational baseline detectors for portfolio eval tables."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from abva.models import TriageResult, VulnFinding


def length_heuristic_score(findings: list[VulnFinding]) -> float:
    if not findings:
        return 0.0
    best = 0.0
