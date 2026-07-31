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

    add("python", sys.version_info >= (3, 11), sys.version.split()[0])
    add("platform", True, platform.platform())
    add("repo_root", (root / "challenges").is_dir(), str(root))
    add("gcc", shutil.which("gcc") is not None, shutil.which("gcc") or "missing")
    add("make", shutil.which("make") is not None, shutil.which("make") or "missing")
    add("docker", shutil.which("docker") is not None, shutil.which("docker") or "missing")
    add("podman", shutil.which("podman") is not None, shutil.which("podman") or "missing")

    for mod in ("pydantic", "typer", "rich", "elftools", "gymnasium", "numpy"):
        try:
            importlib.import_module(mod if mod != "elftools" else "elftools.elf.elffile")
            add(f"import:{mod}", True, "ok")
        except Exception as exc:  # noqa: BLE001
            add(f"import:{mod}", False, str(exc))

    try:
        importlib.import_module("angr")
        add("import:angr", True, "ok")
    except Exception as exc:  # noqa: BLE001
        add("import:angr", False, f"optional on host: {exc}")

    challenges = sorted(
        p.name for p in (root / "challenges").iterdir() if p.is_dir() and (p / "vuln.c").exists()
    )
    add("challenges", len(challenges) >= 20, f"count={len(challenges)}")

    info = detect_platform()
    deploy_ok = info.recommended_runtime != "unavailable"
    add("deploy_runtime", deploy_ok, info.recommended_runtime)

    # Core ok ignores optional angr and optional container engines when native works
    skip_prefixes = ("import:angr",)
    optional_names = {"docker", "podman"}
    if info.can_exec_elf_natively and info.has_gcc:
        optional_names |= {"docker", "podman"}
    ok = all(
        c["ok"]
        for c in checks
        if not c["name"].startswith(skip_prefixes) and c["name"] not in optional_names
    )

    result: dict[str, Any] = {
        "abva_version": __version__,
        "ok": ok and deploy_ok,
        "checks": checks,
        "challenge_count": len(challenges),
        "platform": {
            "system": info.system,
            "recommended_runtime": info.recommended_runtime,
            "invoke_hint": info.invoke_hint,
        },
    }
    if include_deploy:
        result["deploy"] = deploy_matrix(info)
    return result
