"""ABVA runtime configuration (secure defaults + optional abva.toml)."""

from __future__ import annotations

import tomllib
from dataclasses import asdict, dataclass, fields
