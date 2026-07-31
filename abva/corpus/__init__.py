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
    return bytes(b)


def insert_byte(data: bytes, index: int, value: int = 0x41) -> bytes:
    i = index % (len(data) + 1)
    return data[:i] + bytes([value & 0xFF]) + data[i:]


def havoc(data: bytes, seed: int, rounds: int = 4) -> bytes:
    out = data or b"A"
    for r in range(rounds):
        choice = (seed + r) % 3
        if choice == 0:
            out = bitflip(out, seed + r * 3)
        elif choice == 1:
            out = insert_byte(out, seed + r, 0x42 + (r % 20))
        else:
            out = out + bytes([0x0A]) if not out.endswith(b"\n") else out + b"X"
    return out[:4096]


