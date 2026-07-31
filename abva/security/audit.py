"""Append-only JSONL audit trail for industrial traceability."""

from __future__ import annotations

import json
import threading
import time
import uuid
from pathlib import Path
from typing import Any

_lock = threading.Lock()


class AuditLog:
    def __init__(self, path: str | Path = "out/audit/abva_audit.jsonl") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.run_id = str(uuid.uuid4())

    def emit(self, event: str, **fields: Any) -> None:
        record = {
            "ts": time.time(),
            "run_id": self.run_id,
            "event": event,
            **fields,
        }
        line = json.dumps(record, default=str, separators=(",", ":"))
        with _lock:
            with self.path.open("a", encoding="utf-8") as f:
                f.write(line + "\n")


_default: AuditLog | None = None


def get_audit(path: str | Path | None = None) -> AuditLog:
    global _default
    if path is not None:
        return AuditLog(path)
    if _default is None:
        _default = AuditLog()
    return _default
