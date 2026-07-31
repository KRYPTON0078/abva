"""Tests for challenge expected manifests."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "challenges"

EXPECTED = [f"C{i}_" for i in range(1, 21)]  # prefix check via full list below

NAMES = [
    "C1_stack_overflow",
    "C2_menu_overflow",
    "C3_write_what_where",
    "C4_format_string",
    "C5_guarded_path",
    "C6_heap_overflow",
    "C7_integer_wrap",
    "C8_off_by_one",
    "C9_multistage_menu",
    "C10_length_protocol",
    "C11_use_after_free",
    "C12_double_free",
    "C13_nested_protocol",
    "C14_canary_contrast",
    "C15_deep_fsm",
    "C16_uninit_stack",
    "C17_type_confusion",
    "C18_signedness",
    "C19_recursion",
    "C20_overlap_buffers",
]


def test_twenty_challenges_present():
    for n in NAMES:
        d = ROOT / n
        assert (d / "vuln.c").is_file()
        assert (d / "expected.json").is_file()
        data = json.loads((d / "expected.json").read_text(encoding="utf-8"))
        assert "sink_types" in data


def test_makefile_lists_all():
    text = (ROOT / "Makefile").read_text(encoding="utf-8")
    for n in NAMES:
        assert n in text
