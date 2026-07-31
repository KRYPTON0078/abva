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
