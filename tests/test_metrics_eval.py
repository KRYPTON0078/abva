"""Tests for metrics and eval HTML helper."""

from __future__ import annotations

from abva.eval_suite import _html_summary
from abva.metrics import RunMetrics


def test_run_metrics_dict():
    m = RunMetrics()
    m.findings = 2
    m.repro_ok = True
    d = m.as_dict()
    assert d["findings"] == 2
    assert d["repro_ok"] is True
