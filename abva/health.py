"""Environment health / doctor checks for industrial readiness."""

from __future__ import annotations

import importlib
import platform
import shutil
import sys
from typing import Any

from abva import __version__
from abva.platform.detect import deploy_matrix, detect_platform
from abva.security.sandbox import repo_root

