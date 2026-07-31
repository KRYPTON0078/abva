"""Challenge suite integrity: SHA-256 manifests for educational binaries/sources."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_manifest(challenges_root: str | Path) -> dict[str, Any]:
    root = Path(challenges_root)
    entries: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if path.name in ("vuln", "vuln.c", "expected.json"):
            rel = path.relative_to(root).as_posix()
            entries[rel] = sha256_file(path)
    return {
        "algorithm": "sha256",
        "root": "challenges",
        "files": entries,
        "count": len(entries),
    }


def write_manifest(challenges_root: str | Path, out: str | Path) -> Path:
    data = build_manifest(challenges_root)
    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return out_path


def verify_manifest(
    challenges_root: str | Path, manifest_path: str | Path
) -> dict[str, Any]:
    root = Path(challenges_root)
    expected = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    mismatches: list[str] = []
    missing: list[str] = []
    for rel, digest in expected.get("files", {}).items():
        path = root / rel
        if not path.is_file():
            missing.append(rel)
            continue
        if sha256_file(path) != digest:
            mismatches.append(rel)
    ok = not mismatches and not missing
    return {
        "ok": ok,
        "checked": len(expected.get("files", {})),
        "mismatches": mismatches,
        "missing": missing,
    }
