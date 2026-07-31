"""Gymnasium environment wrapping a challenge binary's stdin/stdout.

The agent learns to send menu choices / short tokens to reach a vulnerable
state. Rewards crash or marker strings — never builds exploit payloads.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from abva.rl.curriculum import reward_for_transcript, stages_for

BASE_VOCAB = [
    "0\n",
    "1\n",
    "2\n",
    "3\n",
    "4\n",
    "5\n",
    "OPEN\n",
    "SESAME\n",
    "A" * 16 + "\n",
    "B" * 64 + "\n",
    "C" * 80 + "\n",
    "M" * 64 + "\n",
    "H" * 64 + "\n",
    "%x\n",
    "quit\n",
    "\n",
]


def build_vocab(binary_path: str | Path) -> list[str]:
    vocab = list(BASE_VOCAB)
    for stage in stages_for(binary_path):
        for token in stage.vocab_extra:
            if token not in vocab:
                vocab.append(token)
    return vocab


# Back-compat alias
ACTION_VOCAB = BASE_VOCAB


class BinaryIOEnv(gym.Env):
    """Send vocabulary tokens to a binary; observe stdout hash features."""

    metadata = {"render_modes": []}

    def __init__(
        self,
        binary_path: str | Path,
        max_steps: int = 16,
        timeout_sec: float = 1.0,
        crash_reward: float = 10.0,
        marker: bytes = b"VULN",
        log_episodes: bool = False,
        log_path: str | Path | None = None,
    ) -> None:
        super().__init__()
