"""Curriculum rewards for menu / guarded / multistage / FSM challenges."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CurriculumStage:
    name: str
    markers: tuple[bytes, ...]
    reward: float
