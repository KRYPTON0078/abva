"""Unit tests for models and triage helpers (no angr required)."""

from __future__ import annotations

from abva.models import Protections, Severity, SinkType, VulnFinding
from abva.symbolic.sinks import label_for, parse_sink, severity_for


def test_vuln_finding_roundtrip():
    f = VulnFinding(
        sink_type=SinkType.IP_OVERWRITE,
        description="test",
        crash_input_hex="41414141",
        confidence=0.5,
        severity=Severity.HIGH,
    )
    data = f.model_dump()
    assert data["sink_type"] == "ip_overwrite"
    assert VulnFinding.model_validate(data).crash_input_hex == "41414141"


def test_protections_defaults():
    p = Protections()
    assert p.relro == "none"
    assert p.nx is False


def test_sink_helpers():
    assert "overwrite" in label_for(SinkType.IP_OVERWRITE).lower()
