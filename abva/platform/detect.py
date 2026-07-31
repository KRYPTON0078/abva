"""Host platform detection and deploy runtime recommendations."""

from __future__ import annotations

import os
import platform
import shutil
import sys
from dataclasses import asdict, dataclass
from typing import Any, Literal

RuntimeKind = Literal["docker", "podman", "native", "wsl2", "unavailable"]


@dataclass(frozen=True)
class PlatformInfo:
    system: str
    release: str
    machine: str
    python: str
    is_windows: bool
    is_macos: bool
    is_linux: bool
    is_wsl: bool
    has_docker: bool
    has_podman: bool
    has_gcc: bool
    has_make: bool
    can_exec_elf_natively: bool
    recommended_runtime: RuntimeKind
    invoke_hint: str


def _is_wsl() -> bool:
    if sys.platform != "linux":
        return False
    try:
        text = Path_read("/proc/version").lower()
    except OSError:
        return "WSL_DISTRO_NAME" in os.environ
    return "microsoft" in text or "wsl" in text


def Path_read(path: str) -> str:
    from pathlib import Path

    return Path(path).read_text(encoding="utf-8", errors="ignore")


def detect_platform() -> PlatformInfo:
    system = platform.system()
    is_windows = system == "Windows"
    is_macos = system == "Darwin"
    is_linux = system == "Linux"
    is_wsl = _is_wsl()
    has_docker = shutil.which("docker") is not None
    has_podman = shutil.which("podman") is not None
    has_gcc = shutil.which("gcc") is not None
    has_make = shutil.which("make") is not None
    # Challenge ELFs are Linux x86_64 — only true native on Linux (incl WSL)
    can_exec_elf = is_linux or is_wsl

    if is_windows and not is_wsl:
        if has_docker:
            runtime: RuntimeKind = "docker"
            hint = "docker compose run --rm abva analyze challenges/C1_stack_overflow"
        elif has_podman:
            runtime = "podman"
            hint = "podman compose -f docker-compose.yml -f compose.podman.yml run --rm abva --help"
        else:
            runtime = "unavailable"
            hint = "Install Docker Desktop or use WSL2 Ubuntu + Docker/Podman"
    elif is_macos:
        if has_docker:
            runtime = "docker"
            hint = "docker compose run --rm abva analyze challenges/C1_stack_overflow"
        elif has_podman:
            runtime = "podman"
            hint = "./scripts/run_podman.sh analyze challenges/C1_stack_overflow"
        else:
            runtime = "unavailable"
            hint = "Install Docker Desktop, Colima, or Podman machine"
    else:  # Linux / WSL
        if can_exec_elf and has_gcc and has_make:
            runtime = "native"
            hint = "pip install -e '.[dev]' && make -C challenges all && abva analyze challenges/C1_stack_overflow"
        elif has_docker:
            runtime = "docker"
            hint = "docker compose run --rm abva analyze challenges/C1_stack_overflow"
        elif has_podman:
            runtime = "podman"
            hint = "./scripts/run_podman.sh analyze challenges/C1_stack_overflow"
        elif is_wsl:
            runtime = "wsl2"
            hint = "Inside WSL2: install docker or build challenges with make"
        else:
            runtime = "unavailable"
            hint = "Install gcc/make for native or Docker/Podman for sandbox"

    return PlatformInfo(
        system=system,
        release=platform.release(),
        machine=platform.machine(),
        python=sys.version.split()[0],
        is_windows=is_windows,
        is_macos=is_macos,
        is_linux=is_linux,
        is_wsl=is_wsl,
        has_docker=has_docker,
        has_podman=has_podman,
        has_gcc=has_gcc,
        has_make=has_make,
        can_exec_elf_natively=can_exec_elf,
        recommended_runtime=runtime,
        invoke_hint=hint,
    )


def platform_as_dict(info: PlatformInfo | None = None) -> dict[str, Any]:
    return asdict(info or detect_platform())


def deploy_matrix(info: PlatformInfo | None = None) -> dict[str, Any]:
    info = info or detect_platform()
    return {
        "recommended_runtime": info.recommended_runtime,
        "invoke_hint": info.invoke_hint,
        "paths": {
            "windows": "Docker Desktop or WSL2 — do not exec ELF on native Win32",
            "macos": "Docker Desktop / Colima / Podman machine",
            "linux": "Native pip+make or container sandbox",
            "wsl2": "Treat as Linux; prefer Docker Engine inside WSL",
        },
        "capabilities": {
            "docker": info.has_docker,
            "podman": info.has_podman,
            "gcc": info.has_gcc,
            "make": info.has_make,
            "elf_native": info.can_exec_elf_natively,
        },
        "host": {
            "system": info.system,
            "release": info.release,
            "machine": info.machine,
            "python": info.python,
            "is_wsl": info.is_wsl,
        },
    }
