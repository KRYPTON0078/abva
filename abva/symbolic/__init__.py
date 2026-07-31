"""Symbolic execution package for educational vulnerability discovery."""

from abva.symbolic.engine import SymbolicEngine, explore_for_crashes
from abva.symbolic.presets import preset_for_binary
from abva.symbolic.sinks import label_for, severity_for

__all__ = [
    "SymbolicEngine",
    "explore_for_crashes",
    "preset_for_binary",
    "label_for",
    "severity_for",
]

