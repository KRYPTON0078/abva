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
class AbvaConfig:
    output_root: str = "out"
    models_dir: str = "models"
    max_steps: int = 50_000
    symbolic_timeout_sec: int = 120
    stdin_size: int = 256
    repro_timeout_sec: float = 5.0
    repro_retries: int = 2
    rl_timesteps: int = 2_000
    corpus_mutations: int = 32
    batch_workers: int = 2
    enable_cfg: bool = True
    enable_taint: bool = True
    enable_baselines: bool = True
    enable_corpus: bool = False
    enforce_sandbox: bool = True
    audit_log: str = "out/audit/abva_audit.jsonl"
    require_challenge_tree: bool = True


def default_config() -> AbvaConfig:
    return AbvaConfig()


def harden_config(cfg: AbvaConfig) -> AbvaConfig:
    """Clamp budgets to industrial resource limits."""
    cfg.repro_timeout_sec = clamp_timeout(cfg.repro_timeout_sec)
    cfg.symbolic_timeout_sec = clamp_steps_timeout(cfg.symbolic_timeout_sec)
    cfg.stdin_size = clamp_stdin(cfg.stdin_size)
    cfg.corpus_mutations = clamp_mutations(cfg.corpus_mutations)
    cfg.batch_workers = clamp_workers(cfg.batch_workers)
    cfg.max_steps = max(100, min(cfg.max_steps, 200_000))
    cfg.repro_retries = max(1, min(cfg.repro_retries, 5))
    return cfg


def load_config(path: str | Path | None = None) -> AbvaConfig:
    """Load config from abva.toml if present; otherwise defaults. Always hardened."""
    cfg = default_config()
    candidates: list[Path] = []
    if path:
        candidates.append(Path(path))
    candidates.append(Path("abva.toml"))
    for p in candidates:
        if not p.is_file():
            continue
        data = tomllib.loads(p.read_text(encoding="utf-8"))
        section = data.get("abva", data)
        known = {f.name for f in fields(AbvaConfig)}
        for key, value in section.items():
            if key in known:
                setattr(cfg, key, value)
        break
    return harden_config(cfg)


def config_as_dict(cfg: AbvaConfig) -> dict[str, Any]:
    return asdict(cfg)
