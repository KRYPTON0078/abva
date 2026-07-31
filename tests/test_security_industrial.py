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


def test_sandbox_allows_challenges():
    root = repo_root()
    p = root / "challenges" / "C1_stack_overflow"
    assert assert_challenge_path(p) == p.resolve()


def test_sandbox_blocks_escape(tmp_path: Path):
    with pytest.raises(SandboxError):
        assert_challenge_path(tmp_path)


def test_audit_log(tmp_path: Path):
    log = AuditLog(tmp_path / "a.jsonl")
    log.emit("test_event", ok=True)
    lines = (tmp_path / "a.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["event"] == "test_event"


def test_limits_clamp():
    assert clamp_timeout(999) <= 10.0
    assert clamp_mutations(9999) <= 256


def test_schema_finding():
    validate_finding_dict(
        {
            "sink_type": "crash",
            "description": "x",
            "confidence": 0.5,
            "source": "heuristic",
            "crash_input_hex": "410a",
        }
    )
    with pytest.raises(SchemaError):
        validate_finding_dict({"sink_type": "crash"})


def test_manifest_roundtrip(tmp_path: Path):
    chal = tmp_path / "challenges" / "C1"
    chal.mkdir(parents=True)
    (chal / "vuln.c").write_text("int main(){return 0;}\n", encoding="utf-8")
    (chal / "expected.json").write_text("{}", encoding="utf-8")
    man = write_manifest(tmp_path / "challenges", tmp_path / "MANIFEST.json")
    result = verify_manifest(tmp_path / "challenges", man)
    assert result["ok"] is True
    assert build_manifest(tmp_path / "challenges")["count"] >= 2


def test_harden_config():
    cfg = load_config()
    cfg.repro_timeout_sec = 999
    cfg = harden_config(cfg)
    assert cfg.repro_timeout_sec <= 10


def test_doctor_runs():
    report = doctor()
    assert "checks" in report
    assert report["abva_version"]


def test_heuristics_c16_c20():
    assert (
        _heuristic_overflow_candidates(Path("challenges/C16_uninit_stack/vuln"))[0].sink_type
        == SinkType.IP_OVERWRITE
    )
    assert (
        _heuristic_overflow_candidates(Path("challenges/C18_signedness/vuln"))[0].sink_type
        == SinkType.INTEGER_WRAP
    )
    assert (
        _heuristic_overflow_candidates(Path("challenges/C20_overlap_buffers/vuln"))[0].sink_type
        == SinkType.IP_OVERWRITE
    )
