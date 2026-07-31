"""Path sandboxing — only allow analysis of in-repo challenge trees."""

from __future__ import annotations

from pathlib import Path


class SandboxError(ValueError):
    """Raised when a path escapes the allowed roots."""


def repo_root(start: Path | None = None) -> Path:
    """Locate repository root by walking up for pyproject.toml / challenges/."""
    cur = (start or Path.cwd()).resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / "challenges").is_dir() and (candidate / "pyproject.toml").is_file():
            return candidate
    return cur


def allowed_roots(root: Path | None = None) -> list[Path]:
    base = root or repo_root()
    return [
        (base / "challenges").resolve(),
        (base / "out").resolve(),
        (base / "models").resolve(),
    ]
