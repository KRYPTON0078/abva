"""Challenge-tuned symbolic exploration budgets and stdin sizes."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ExplorePreset:
    name: str
    max_steps: int = 50_000
    timeout_sec: int = 120
    stdin_size: int = 256
    prefer_printable: bool = True
    notes: str = ""


DEFAULT = ExplorePreset(name="default")

PRESETS: dict[str, ExplorePreset] = {
    "c1_stack_overflow": ExplorePreset(
        "c1", max_steps=40_000, stdin_size=128, notes="classic overflow"
    ),
    "c2_menu_overflow": ExplorePreset(
        "c2", max_steps=60_000, stdin_size=160, notes="menu gated"
    ),
    "c3_write_what_where": ExplorePreset(
        "c3", max_steps=30_000, stdin_size=96, notes="www toy"
    ),
    "c4_format_string": ExplorePreset(
        "c4", max_steps=30_000, stdin_size=64, notes="format string"
    ),
    "c5_guarded_path": ExplorePreset(
        "c5", max_steps=80_000, stdin_size=200, notes="token gate"
    ),
    "c6_heap_overflow": ExplorePreset(
        "c6", max_steps=50_000, stdin_size=256, notes="heap-adjacent"
    ),
    "c7_integer_wrap": ExplorePreset(
        "c7", max_steps=40_000, stdin_size=128, notes="int wrap"
    ),
    "c8_off_by_one": ExplorePreset(
        "c8", max_steps=40_000, stdin_size=96, notes="off-by-one"
    ),
    "c9_multistage_menu": ExplorePreset(
        "c9", max_steps=90_000, stdin_size=220, notes="deep menu"
    ),
    "c10_length_protocol": ExplorePreset(
        "c10", max_steps=50_000, stdin_size=300, notes="len-prefix protocol"
    ),
    "c11_use_after_free": ExplorePreset(
        "c11", max_steps=40_000, stdin_size=96, notes="uaf toy"
    ),
    "c12_double_free": ExplorePreset(
        "c12", max_steps=40_000, stdin_size=64, notes="double free"
    ),
    "c13_nested_protocol": ExplorePreset(
        "c13", max_steps=60_000, stdin_size=400, prefer_printable=False, notes="nested framing"
    ),
    "c14_canary_contrast": ExplorePreset(
        "c14", max_steps=40_000, stdin_size=128, notes="canary contrast"
    ),
    "c15_deep_fsm": ExplorePreset(
        "c15", max_steps=100_000, stdin_size=240, notes="5-state FSM"
    ),
    "c16_uninit_stack": ExplorePreset(
        "c16", max_steps=40_000, stdin_size=128, notes="uninit stack"
    ),
    "c17_type_confusion": ExplorePreset(
        "c17", max_steps=40_000, stdin_size=96, notes="type confusion"
    ),
    "c18_signedness": ExplorePreset(
        "c18", max_steps=40_000, stdin_size=128, notes="signedness"
    ),
    "c19_recursion": ExplorePreset(
        "c19", max_steps=50_000, stdin_size=160, notes="recursion"
    ),
    "c20_overlap_buffers": ExplorePreset(
        "c20", max_steps=60_000, stdin_size=160, notes="overlap buffers"
    ),
}


def preset_for_binary(binary_path: str | Path) -> ExplorePreset:
    name = Path(binary_path).resolve().parent.name.lower()
    if name in PRESETS:
        return PRESETS[name]
    for key, preset in PRESETS.items():
        if key in name or name.endswith(key):
            return preset
    return DEFAULT
