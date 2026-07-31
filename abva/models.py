"""Shared data models for ABVA findings and triage results."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class SinkType(str, Enum):
    IP_OVERWRITE = "ip_overwrite"
    WRITE_WHAT_WHERE = "write_what_where"
