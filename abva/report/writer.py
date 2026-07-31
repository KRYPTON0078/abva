"""Write finding.json, REPORT.md, and crash input artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from abva.models import AnalysisResult
from abva.report.templates import (
    baseline_section,
    cfg_section,
    ethics_banner,
    expected_compare,
    finding_block,
