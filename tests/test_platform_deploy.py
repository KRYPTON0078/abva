"""Tests for multi-platform detection helpers."""

from __future__ import annotations

from abva.health import doctor
from abva.platform.detect import deploy_matrix, detect_platform, platform_as_dict


def test_detect_platform_fields():
    info = detect_platform()
    assert info.system
    assert info.python
    assert info.recommended_runtime in {
        "docker",
        "podman",
        "native",
        "wsl2",
        "unavailable",
    }
    assert isinstance(info.invoke_hint, str) and len(info.invoke_hint) > 5


def test_deploy_matrix_keys():
    matrix = deploy_matrix()
    assert "recommended_runtime" in matrix
    assert "capabilities" in matrix
    assert "paths" in matrix
    assert "windows" in matrix["paths"]
    d = platform_as_dict()
    assert "is_windows" in d


def test_doctor_includes_deploy():
    report = doctor(include_deploy=True)
    assert "deploy" in report
    assert "platform" in report
    assert "recommended_runtime" in report["platform"]
    names = {c["name"] for c in report["checks"]}
    assert "deploy_runtime" in names
    assert "docker" in names
