"""Crash reproduction — feed inputs and capture exit/signal. No payloads."""

from __future__ import annotations

import json
import os
import signal
import subprocess
import time
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class ReproResult:
    ok: bool
    crashed: bool
    exit_code: int | None
    signal_num: int | None
    signal_name: str | None
    stdout: str
    stderr: str
    duration_sec: float
    attempt: int = 1
    timed_out: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


def _signal_name(sig: int | None) -> str | None:
    if sig is None:
        return None
    try:
        return signal.Signals(sig).name
    except (ValueError, AttributeError):
        return f"SIG_{sig}"


def reproduce_crash(
    binary: str | Path,
    crash_input: bytes,
    timeout_sec: float = 5.0,
    cwd: str | Path | None = None,
    retries: int = 2,
) -> ReproResult:
    """Run binary with crash_input on stdin; report crash/exit. Educational only."""
    binary = Path(binary).resolve()
    if not binary.is_file():
        raise FileNotFoundError(binary)

    last: ReproResult | None = None
    attempts = max(1, retries)
    for attempt in range(1, attempts + 1):
        last = _once(binary, crash_input, timeout_sec, cwd, attempt)
        if last.ok and (last.crashed or last.exit_code == 0):
            return last
        if last.ok and last.crashed:
            return last
        # Retry on OSError-style failures already encoded as ok=False
        if last.ok:
            return last
    assert last is not None
    return last


def _once(
    binary: Path,
    crash_input: bytes,
    timeout_sec: float,
    cwd: str | Path | None,
    attempt: int,
) -> ReproResult:
    start = time.monotonic()
    try:
        proc = subprocess.run(
            [str(binary)],
            input=crash_input,
            capture_output=True,
            timeout=timeout_sec,
            cwd=str(cwd) if cwd else str(binary.parent),
            check=False,
        )
        duration = time.monotonic() - start
        rc = proc.returncode
        sig = None
        if rc is not None and rc < 0:
            sig = -rc
        crashed = sig is not None or rc not in (0, None)
        if sig in (getattr(signal, "SIGSEGV", 11), getattr(signal, "SIGABRT", 6), 11, 6):
            crashed = True

        return ReproResult(
            ok=True,
            crashed=crashed,
            exit_code=rc,
            signal_num=sig,
            signal_name=_signal_name(sig),
            stdout=proc.stdout.decode("utf-8", errors="replace")[:4000],
            stderr=proc.stderr.decode("utf-8", errors="replace")[:4000],
            duration_sec=duration,
            attempt=attempt,
            timed_out=False,
        )
    except subprocess.TimeoutExpired as exc:
        duration = time.monotonic() - start
        return ReproResult(
            ok=False,
            crashed=False,
            exit_code=None,
            signal_num=None,
            signal_name=None,
            stdout=(exc.stdout or b"").decode("utf-8", errors="replace")[:4000],
            stderr=(exc.stderr or b"").decode("utf-8", errors="replace")[:4000],
            duration_sec=duration,
            attempt=attempt,
            timed_out=True,
        )
    except OSError as exc:
        duration = time.monotonic() - start
        return ReproResult(
            ok=False,
            crashed=False,
            exit_code=None,
            signal_num=None,
            signal_name=None,
            stdout="",
            stderr=f"OSError: {exc} (run inside Docker sandbox on Linux)",
            duration_sec=duration,
            attempt=attempt,
            timed_out=False,
        )


def write_repro_json(path: Path, records: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    return path


def write_demo_crash_script(output_dir: Path, binary_rel: str, crash_path: str) -> Path:
    """Emit a safe demo script that only feeds crash input and prints status."""
    output_dir.mkdir(parents=True, exist_ok=True)
    script = output_dir / "demo_crash.py"
    script.write_text(
        f'''#!/usr/bin/env python3
"""Safe educational crash demo — feeds crash input only. No ROP/shellcode."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

BINARY = Path(__file__).resolve().parent.parent.parent / {binary_rel!r}
CRASH = Path(__file__).resolve().parent / {crash_path!r}


def main() -> int:
    data = CRASH.read_bytes()
    print(f"[demo] binary={{BINARY}}")
    print(f"[demo] crash_input_bytes={{len(data)}}")
    try:
        p = subprocess.run([str(BINARY)], input=data, capture_output=True, timeout=5)
    except OSError as e:
        print(f"[demo] cannot exec (use Docker): {{e}}")
        return 2
    print(f"[demo] returncode={{p.returncode}}")
    if p.stdout:
        print("[demo] stdout:", p.stdout[:500])
    if p.stderr:
        print("[demo] stderr:", p.stderr[:500])
    print("[demo] This script intentionally does NOT build exploits.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
''',
        encoding="utf-8",
    )
    try:
        os.chmod(script, 0o755)
    except OSError:
        pass
    return script
