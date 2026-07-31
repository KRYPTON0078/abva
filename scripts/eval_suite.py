#!/usr/bin/env python3
"""CLI wrapper for suite evaluation."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from abva.eval_suite import run_eval


def main(argv: list[str] | None = None) -> int:
    argv = argv or sys.argv[1:]
    root = Path(argv[0]) if argv else Path("challenges")
