"""CFG / call-graph summaries for educational reports."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from elftools.elf.elffile import ELFFile
from elftools.elf.sections import SymbolTableSection

logger = logging.getLogger(__name__)

