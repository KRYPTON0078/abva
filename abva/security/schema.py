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
