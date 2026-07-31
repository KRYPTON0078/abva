"""Evaluate ABVA against challenge expected.json manifests."""

from __future__ import annotations

import json
from pathlib import Path


def run_eval(challenges_root: Path, output_root: Path) -> dict:
    from abva.pipeline import analyze_challenge

    challenges_root = Path(challenges_root)
    output_root = Path(output_root)
    eval_dir = output_root / "eval"
    eval_dir.mkdir(parents=True, exist_ok=True)

    results = []
    detected = 0
    repro_ok = 0
    sink_hits = 0
    sink_expected = 0

    dirs = sorted(
        p
        for p in challenges_root.iterdir()
        if p.is_dir() and (p / "expected.json").exists()
    )
