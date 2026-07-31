"""Comparative educational baseline detectors for portfolio eval tables."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from abva.models import TriageResult, VulnFinding


def length_heuristic_score(findings: list[VulnFinding]) -> float:
    if not findings:
        return 0.0
    best = 0.0
    for f in findings:
        raw = bytes.fromhex(f.crash_input_hex or "")
        best = max(best, min(1.0, len(raw) / 128.0) * 0.5 + f.confidence * 0.5)
    return round(best, 3)


def dangerous_import_score(triage: TriageResult) -> float:
    if not triage.dangerous_imports:
        return 0.0
    return round(min(1.0, 0.2 * len(triage.dangerous_imports)), 3)


def menu_depth_score(challenge: str, findings: list[VulnFinding]) -> float:
    name = challenge.lower()
    depth = 0.2
    if "menu" in name:
        depth = 0.5
    if "multistage" in name or "fsm" in name or "guarded" in name:
        depth = 0.75
    if any(f.source == "rl" for f in findings):
        depth = min(1.0, depth + 0.2)
    return round(depth, 3)


def compare_baselines(
    challenge: str,
    triage: TriageResult,
    findings: list[VulnFinding],
) -> dict[str, Any]:
    scores = {
        "length_heuristic": length_heuristic_score(findings),
        "dangerous_imports": dangerous_import_score(triage),
        "menu_depth": menu_depth_score(challenge, findings),
    }
    abva = round(
        max((f.confidence for f in findings), default=0.0),
        3,
    )
    scores["abva_top_confidence"] = abva
    scores["delta_vs_length"] = round(abva - scores["length_heuristic"], 3)
    scores["winner"] = max(scores, key=lambda k: scores[k] if k != "winner" else -1)
    return scores


def compare_from_binary(binary_path: str | Path, findings: list[VulnFinding]) -> dict[str, Any]:
    from abva.triage import triage_elf

    path = Path(binary_path)
    triage = triage_elf(path)
    return compare_baselines(path.parent.name, triage, findings)
