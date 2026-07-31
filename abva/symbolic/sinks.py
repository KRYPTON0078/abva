"""Sink taxonomy helpers for educational classification."""

from __future__ import annotations

from abva.models import Severity, SinkType

DANGEROUS_FUNCS = (
    "gets",
    "strcpy",
    "strcat",
    "sprintf",
    "vsprintf",
    "scanf",
    "printf",
    "fprintf",
    "read",
    "memcpy",
    "free",
)

