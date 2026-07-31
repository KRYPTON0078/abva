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


def mutate_seed(seed_input: bytes, n: int = 32, salt: str = "abva") -> list[bytes]:
    """Return n deterministic mutants from a seed crash candidate."""
    out: list[bytes] = [seed_input]
    digest = hashlib.sha256(salt.encode() + seed_input).digest()
    base = int.from_bytes(digest[:4], "little")
    for i in range(1, n):
        out.append(havoc(seed_input, base + i * 17, rounds=3 + (i % 3)))
    # unique preserve order
    seen: set[bytes] = set()
    uniq: list[bytes] = []
    for item in out:
        if item in seen:
            continue
        seen.add(item)
        uniq.append(item)
    return uniq


def write_corpus(entries: list[bytes], output_dir: str | Path) -> Path:
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    for i, blob in enumerate(entries):
        (root / f"mut_{i:04d}.bin").write_bytes(blob)
    (root / "manifest.txt").write_text(
        "\n".join(f"mut_{i:04d}.bin\t{len(b)}" for i, b in enumerate(entries)),
        encoding="utf-8",
    )
    return root
