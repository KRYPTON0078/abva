"""Train a small PPO agent to navigate menu / guarded challenge binaries."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from abva.rl.env import BinaryIOEnv

logger = logging.getLogger(__name__)


def train_menu_agent(
