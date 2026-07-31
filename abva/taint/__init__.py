"""Educational taint annotations: stdin → sink labels for reports."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from abva.models import TriageResult, VulnFinding
from abva.symbolic.sinks import label_for


def annotate_taint(
    triage: TriageResult,
    findings: list[VulnFinding],
