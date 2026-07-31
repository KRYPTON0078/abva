"""End-to-end analysis pipeline with industrial sandboxing and audit."""

from __future__ import annotations

import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from abva import plugins
from abva.baselines import compare_baselines
from abva.cfg import summarize_cfg
from abva.config import AbvaConfig, load_config
