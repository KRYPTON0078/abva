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
    out = Path(argv[1]) if len(argv) > 1 else Path("out")
    summary = run_eval(root, out)
    print(json.dumps(summary, indent=2))
    return 0 if summary.get("pass_threshold") else 1


if __name__ == "__main__":
    raise SystemExit(main())
