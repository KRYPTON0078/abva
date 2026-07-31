"""Tests for educational heuristic fallbacks and report rendering."""

from __future__ import annotations

from pathlib import Path

from abva.models import AnalysisResult, SinkType, TriageResult, VulnFinding
from abva.report.writer import render_markdown, write_reports
from abva.symbolic.engine import _heuristic_overflow_candidates
from abva.symbolic.presets import preset_for_binary


def test_heuristic_c1():
    findings = _heuristic_overflow_candidates(Path("challenges/C1_stack_overflow/vuln"))
    assert findings
    assert findings[0].sink_type == SinkType.IP_OVERWRITE
    assert findings[0].crash_input_hex


def test_heuristic_c2_menu():
    findings = _heuristic_overflow_candidates(Path("challenges/C2_menu_overflow/vuln"))
    assert findings[0].sink_type == SinkType.IP_OVERWRITE
    assert "320a" in findings[0].crash_input_hex  # '2\n'


def test_heuristic_c6_heap():
    findings = _heuristic_overflow_candidates(Path("challenges/C6_heap_overflow/vuln"))
    assert findings[0].sink_type == SinkType.HEAP_OVERFLOW


def test_heuristic_c7_wrap():
    findings = _heuristic_overflow_candidates(Path("challenges/C7_integer_wrap/vuln"))
    assert findings[0].sink_type == SinkType.INTEGER_WRAP


def test_heuristic_c8_obo():
    findings = _heuristic_overflow_candidates(Path("challenges/C8_off_by_one/vuln"))
    assert findings[0].sink_type == SinkType.OFF_BY_ONE


def test_heuristic_c9_multi():
    findings = _heuristic_overflow_candidates(Path("challenges/C9_multistage_menu/vuln"))
    assert findings[0].sink_type == SinkType.IP_OVERWRITE


def test_heuristic_c10_proto():
    findings = _heuristic_overflow_candidates(Path("challenges/C10_length_protocol/vuln"))
    assert findings[0].sink_type == SinkType.PROTOCOL


def test_presets():
    p = preset_for_binary("challenges/C9_multistage_menu/vuln")
    assert p.name == "c9"
    assert p.max_steps >= 50_000


def test_write_reports(tmp_path: Path):
    result = AnalysisResult(
        challenge="C1_stack_overflow",
        triage=TriageResult(path="x", arch="x64", bits=64),
        findings=[
            VulnFinding(
                sink_type=SinkType.IP_OVERWRITE,
                description="demo",
                crash_input_hex="410a",
                confidence=0.4,
            )
        ],
        repro_ok=False,
        repro_records=[{"ok": False}],
    )
    out = write_reports(
        result, tmp_path / "C1_stack_overflow", expected_sinks=["ip_overwrite"]
    )
    assert (out / "REPORT.md").exists()
    assert (out / "finding.json").exists()
    assert (out / "repro.json").exists()
    assert (out / "crash.bin").read_bytes() == b"A\n"
    assert (out / "demo_crash.py").exists()
    md = render_markdown(result, expected_sinks=["ip_overwrite"])
    assert "Ethics" in md
    assert "Mitigation" in md
    assert "expected.json" in md.lower() or "Expected sinks" in md
