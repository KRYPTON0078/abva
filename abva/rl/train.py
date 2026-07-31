"""Train a small PPO agent to navigate menu / guarded challenge binaries."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from abva.rl.env import BinaryIOEnv

logger = logging.getLogger(__name__)


def train_menu_agent(
    binary_path: str | Path,
    total_timesteps: int = 5_000,
    model_dir: str | Path = "models",
    seed: int = 42,
    seeds: list[int] | None = None,
) -> Path:
    """Train PPO on BinaryIOEnv and save the model + metrics JSON."""
