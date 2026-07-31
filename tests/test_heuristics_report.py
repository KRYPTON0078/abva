"""Tests for educational heuristic fallbacks and report rendering."""

from __future__ import annotations

from pathlib import Path

from abva.models import AnalysisResult, SinkType, TriageResult, VulnFinding
from abva.report.writer import render_markdown, write_reports
from abva.symbolic.engine import _heuristic_overflow_candidates
from abva.symbolic.presets import preset_for_binary


def test_heuristic_c1():
    findings = _heuristic_overflow_candidates(Path("challenges/C1_stack_overflow/vuln"))
