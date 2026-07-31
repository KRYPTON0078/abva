"""Lightweight JSON-shape validation for findings / triage (no external deps)."""

from __future__ import annotations

from typing import Any


class SchemaError(ValueError):
    pass


REQUIRED_FINDING = (
    "sink_type",
    "description",
    "confidence",
    "source",
)

REQUIRED_TRIAGE = (
    "path",
    "arch",
    "bits",
    "protections",
)


def validate_finding_dict(data: dict[str, Any]) -> dict[str, Any]:
    missing = [k for k in REQUIRED_FINDING if k not in data]
