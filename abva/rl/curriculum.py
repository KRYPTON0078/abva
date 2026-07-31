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
            CurriculumStage("s1", (b"STATE1",), 0.4, ("1\n",)),
            CurriculumStage("s2", (b"STATE2",), 0.6, ("2\n",)),
            CurriculumStage("s3", (b"STATE3",), 0.8, ("3\n",)),
            CurriculumStage("s4", (b"STATE4",), 1.0, ("4\n",)),
            CurriculumStage("vuln", (b"VULN", b"STATE5"), 2.5, ("5\n", "F" * 64 + "\n")),
        ]
    if "multistage_menu" in name or name.endswith("c9_multistage_menu"):
        return [
            CurriculumStage("stage1", (b"STAGE1", b"Menu"), 0.5, ("1\n",)),
            CurriculumStage("stage2", (b"STAGE2",), 1.0, ("2\n",)),
            CurriculumStage("vuln", (b"VULN",), 2.0, ("3\n", "M" * 64 + "\n")),
        ]
    if "guarded_path" in name:
        return [
            CurriculumStage("gate", (b"Gate",), 0.5, ("1\n", "OPEN\n", "SESAME\n")),
            CurriculumStage("unlock", (b"VULN unlocked", b"VULN"), 2.0, ("2\n",)),
        ]
    if "menu_overflow" in name:
        return [
            CurriculumStage("menu", (b"Menu",), 0.3, ("1\n", "2\n")),
            CurriculumStage("vuln", (b"VULN",), 2.0, ("2\n", "B" * 64 + "\n")),
        ]
    if "use_after_free" in name:
        return [
            CurriculumStage("alloc", (b"alloc", b"ALLOC"), 0.5, ("1\n",)),
            CurriculumStage("free", (b"free", b"FREE"), 0.8, ("2\n",)),
            CurriculumStage("uaf", (b"VULN", b"UAF"), 2.0, ("3\n",)),
        ]
    return [
        CurriculumStage("any", (b"VULN",), 1.0),
    ]


def reward_for_transcript(binary_path: str | Path, transcript: bytes) -> float:
    total = 0.0
    for stage in stages_for(binary_path):
        if any(m in transcript for m in stage.markers):
            total += stage.reward
    return total
