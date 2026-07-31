"""Curriculum rewards for menu / guarded / multistage / FSM challenges."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CurriculumStage:
    name: str
    markers: tuple[bytes, ...]
    reward: float
    vocab_extra: tuple[str, ...] = ()


def stages_for(binary_path: str | Path) -> list[CurriculumStage]:
    name = Path(binary_path).resolve().parent.name.lower()
    if "deep_fsm" in name:
        return [
