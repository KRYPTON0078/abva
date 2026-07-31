"""Industrial security hardening tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from abva.config import harden_config, load_config
from abva.health import doctor
from abva.models import SinkType
from abva.security.audit import AuditLog
from abva.security.integrity import build_manifest, write_manifest, verify_manifest
from abva.security.limits import clamp_mutations, clamp_timeout
from abva.security.sandbox import SandboxError, assert_challenge_path, repo_root
from abva.security.schema import SchemaError, validate_finding_dict
from abva.symbolic.engine import _heuristic_overflow_candidates


