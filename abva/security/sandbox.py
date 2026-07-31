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


def assert_under(path: Path, roots: list[Path] | None = None) -> Path:
    """Resolve path and ensure it is under one of the allowed roots."""
    resolved = path.resolve()
    roots = roots or allowed_roots()
    for root in roots:
        try:
            resolved.relative_to(root)
            return resolved
        except ValueError:
            continue
    # Also allow challenge path that is the challenges root itself
    for root in roots:
        if resolved == root:
            return resolved
    raise SandboxError(
        f"Path escapes sandbox: {resolved}. Allowed roots: "
        + ", ".join(str(r) for r in roots)
    )


def assert_challenge_path(path: Path) -> Path:
    """Ensure path is under challenges/ (for binaries / challenge dirs)."""
    base = repo_root()
    challenges = (base / "challenges").resolve()
    resolved = path.resolve()
    try:
        resolved.relative_to(challenges)
    except ValueError as exc:
        raise SandboxError(
            f"Challenge path must live under {challenges}: got {resolved}"
        ) from exc
    return resolved
