"""Markdown fragment templates for educational reports."""

from __future__ import annotations

from abva.models import AnalysisResult, Protections, VulnFinding
from abva.symbolic.sinks import label_for


def ethics_banner() -> str:
    return (
        "> **Ethics:** This report is for educational vulnerability discovery and crash\n"
        "> reproduction inside a controlled sandbox. ABVA does **not** generate ROP chains,\n"
        "> shellcode, or weaponized exploit scripts.\n"
