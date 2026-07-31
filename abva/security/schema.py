"""Lightweight JSON-shape validation for findings / triage (no external deps)."""

from __future__ import annotations

from typing import Any


class SchemaError(ValueError):
    pass


REQUIRED_FINDING = (
    "sink_type",
    "description",
    "confidence",
    "source",
)

REQUIRED_TRIAGE = (
    "path",
    "arch",
    "bits",
    "protections",
)


def validate_finding_dict(data: dict[str, Any]) -> dict[str, Any]:
    missing = [k for k in REQUIRED_FINDING if k not in data]
    if missing:
        raise SchemaError(f"finding missing keys: {missing}")
    conf = data.get("confidence")
    if not isinstance(conf, (int, float)) or not (0.0 <= float(conf) <= 1.0):
        raise SchemaError("confidence must be float in [0,1]")
    if data.get("crash_input_hex") is not None:
        hex_s = data["crash_input_hex"]
        if not isinstance(hex_s, str) or (len(hex_s) % 2) != 0:
            raise SchemaError("crash_input_hex must be even-length hex string")
        try:
            bytes.fromhex(hex_s)
        except ValueError as exc:
            raise SchemaError("crash_input_hex is not valid hex") from exc
    return data


def validate_triage_dict(data: dict[str, Any]) -> dict[str, Any]:
    missing = [k for k in REQUIRED_TRIAGE if k not in data]
    if missing:
        raise SchemaError(f"triage missing keys: {missing}")
    if not isinstance(data.get("protections"), dict):
        raise SchemaError("protections must be an object")
    return data


def validate_analysis_dict(data: dict[str, Any]) -> dict[str, Any]:
    if "challenge" not in data or "triage" not in data or "findings" not in data:
        raise SchemaError("analysis requires challenge, triage, findings")
    validate_triage_dict(data["triage"])
    if not isinstance(data["findings"], list):
        raise SchemaError("findings must be a list")
    for f in data["findings"]:
        if not isinstance(f, dict):
            raise SchemaError("each finding must be an object")
        validate_finding_dict(f)
    return data
