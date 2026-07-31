"""Resource limits for sandboxed subprocess / analysis budgets."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ResourceLimits:
    max_repro_timeout_sec: float = 10.0
    max_symbolic_timeout_sec: int = 300
    max_stdin_size: int = 4096
    max_corpus_mutations: int = 256
    max_batch_workers: int = 4
    max_crash_input_bytes: int = 65536


DEFAULT_LIMITS = ResourceLimits()


def clamp_timeout(value: float, limits: ResourceLimits = DEFAULT_LIMITS) -> float:
    return max(0.1, min(float(value), limits.max_repro_timeout_sec))


def clamp_steps_timeout(sec: int, limits: ResourceLimits = DEFAULT_LIMITS) -> int:
    return max(1, min(int(sec), limits.max_symbolic_timeout_sec))


def clamp_stdin(size: int, limits: ResourceLimits = DEFAULT_LIMITS) -> int:
    return max(8, min(int(size), limits.max_stdin_size))


def clamp_mutations(n: int, limits: ResourceLimits = DEFAULT_LIMITS) -> int:
    return max(1, min(int(n), limits.max_corpus_mutations))


def clamp_workers(n: int, limits: ResourceLimits = DEFAULT_LIMITS) -> int:
    return max(1, min(int(n), limits.max_batch_workers))
