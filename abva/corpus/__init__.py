"""Deterministic educational input mutators (crash-candidate corpus only)."""

from __future__ import annotations

import hashlib
from pathlib import Path


def bitflip(data: bytes, index: int) -> bytes:
    if not data:
        return b"\x00"
    i = index % len(data)
    b = bytearray(data)
    b[i] ^= 0x01 << (index % 8)
