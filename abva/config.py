"""ABVA runtime configuration (secure defaults + optional abva.toml)."""

from __future__ import annotations

import tomllib
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Any

from abva.security.limits import (
    DEFAULT_LIMITS,
    clamp_mutations,
    clamp_stdin,
    clamp_steps_timeout,
    clamp_timeout,
    clamp_workers,
)


@dataclass
