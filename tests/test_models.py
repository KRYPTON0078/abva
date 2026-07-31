"""Unit tests for models and triage helpers (no angr required)."""

from __future__ import annotations

from abva.models import Protections, Severity, SinkType, VulnFinding
from abva.symbolic.sinks import label_for, parse_sink, severity_for

