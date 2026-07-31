"""Environment health / doctor checks for industrial readiness."""

from __future__ import annotations

import importlib
import platform
import shutil
import sys
from typing import Any

from abva import __version__
from abva.platform.detect import deploy_matrix, detect_platform
from abva.security.sandbox import repo_root


def doctor(*, include_deploy: bool = True) -> dict[str, Any]:
    root = repo_root()
    checks: list[dict[str, Any]] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": ok, "detail": detail})
