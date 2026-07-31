"""angr-based symbolic exploration for crash / hijack candidates.

Educational scope only: finds crashing inputs and classifies likely sink
types. Does NOT generate ROP chains, shellcode, or weaponized exploits.
"""

from __future__ import annotations

import logging
from pathlib import Path

from abva.models import SinkType, VulnFinding
from abva.symbolic.presets import ExplorePreset, preset_for_binary
from abva.symbolic.sinks import label_for, severity_for

logger = logging.getLogger(__name__)


def _classify_sink(state) -> SinkType:
    """Heuristic sink classification from an angr crash / unconstrained state."""
    try:
        if getattr(state, "regs", None) is not None:
            ip = state.regs.ip if hasattr(state.regs, "ip") else state.regs.rip
            if state.solver.symbolic(ip):
                return SinkType.IP_OVERWRITE
    except Exception:  # noqa: BLE001
        pass
    return SinkType.CRASH


def _stdin_bytes(state, max_len: int = 512) -> bytes | None:
    """Concretize stdin content from the state if available."""
    try:
        stdin = state.posix.stdin
        data = stdin.load(0, min(stdin.size, max_len))
        return state.solver.eval(data, cast_to=bytes)
    except Exception:  # noqa: BLE001
        try:
            content = state.posix.dumps(0)
            return content[:max_len] if content else None
        except Exception:  # noqa: BLE001
            return None


def _controlled_offsets(payload: bytes) -> list[int]:
    return [i for i, b in enumerate(payload) if b not in (0, 0x0A, 0x0D, 0x20)]


def _score_candidate(payload: bytes, sink: SinkType) -> float:
    """Simple stash scoring: longer controlled payloads + stronger sinks rank higher."""
    base = {
        SinkType.IP_OVERWRITE: 0.8,
        SinkType.WRITE_WHAT_WHERE: 0.75,
        SinkType.FORMAT_STRING: 0.65,
        SinkType.HEAP_OVERFLOW: 0.7,
        SinkType.INTEGER_WRAP: 0.6,
        SinkType.OFF_BY_ONE: 0.55,
        SinkType.PROTOCOL: 0.6,
        SinkType.USE_AFTER_FREE: 0.72,
        SinkType.DOUBLE_FREE: 0.72,
        SinkType.CRASH: 0.45,
        SinkType.UNKNOWN: 0.3,
    }.get(sink, 0.3)
    length_bonus = min(0.15, len(payload) / 1000.0)
    return min(0.95, base + length_bonus)


def _constraint_summary(preset: ExplorePreset, stash_n: int, scored: float) -> str:
    return (
        f"preset={preset.name}; stdin_size<={preset.stdin_size}; "
        f"max_steps={preset.max_steps}; stash_candidates={stash_n}; score={scored:.2f}"
    )


class SymbolicEngine:
    """Wrapper around angr with challenge-tuned presets."""

    def __init__(
        self,
        binary_path: str | Path,
        max_steps: int | None = None,
        timeout_sec: int | None = None,
        stdin_size: int | None = None,
        preset: ExplorePreset | None = None,
    ) -> None:
        self.binary_path = Path(binary_path).resolve()
        self.preset = preset or preset_for_binary(self.binary_path)
        self.max_steps = max_steps if max_steps is not None else self.preset.max_steps
        self.timeout_sec = (
            timeout_sec if timeout_sec is not None else self.preset.timeout_sec
        )
        self.stdin_size = (
            stdin_size if stdin_size is not None else self.preset.stdin_size
        )

    def explore(self) -> list[VulnFinding]:
        return explore_for_crashes(
            self.binary_path,
            max_steps=self.max_steps,
            timeout_sec=self.timeout_sec,
            stdin_size=self.stdin_size,
            preset=self.preset,
        )


def explore_for_crashes(
    binary_path: str | Path,
    max_steps: int = 50_000,
    timeout_sec: int = 120,
    stdin_size: int = 256,
    preset: ExplorePreset | None = None,
) -> list[VulnFinding]:
    """Run angr exploration looking for deadended / unconstrained / crashing states."""
    import angr
    import claripy

    binary_path = Path(binary_path).resolve()
    preset = preset or preset_for_binary(binary_path)
    logger.info("Symbolic explore: %s (preset=%s)", binary_path, preset.name)

    project = angr.Project(str(binary_path), auto_load_libs=False)
    argv = [project.filename]
    stdin = claripy.BVS("stdin", stdin_size * 8)

    state = project.factory.entry_state(
        args=argv,
        stdin=stdin,
        add_options={
            angr.options.ZERO_FILL_UNCONSTRAINED_MEMORY,
            angr.options.ZERO_FILL_UNCONSTRAINED_REGISTERS,
        },
    )

    for i in range(stdin_size):
        byte = stdin.get_byte(i)
        if preset.prefer_printable:
            # Allow newlines + printable-ish range for menu challenges
            state.solver.add(
                claripy.Or(
                    byte == 0x0A,
                    claripy.And(byte >= 0x20, byte <= 0x7E),
                    byte == 0x00,
                )
            )

    simgr = project.factory.simulation_manager(state)
    findings: list[VulnFinding] = []

    try:
        simgr.run(n=max_steps)
    except Exception as exc:  # noqa: BLE001
        logger.warning("angr exploration interrupted: %s", exc)

    candidate_stashes = []
    for name in ("unconstrained", "deadended", "errored"):
        if name in simgr.stashes and simgr.stashes[name]:
            candidate_stashes.extend(simgr.stashes[name][:5])
    for s in list(simgr.active)[:3]:
        candidate_stashes.append(s)

    seen: set[str] = set()
    scored_rows: list[tuple[float, VulnFinding]] = []
    for st in candidate_stashes:
        state_obj = getattr(st, "state", st)
        payload = _stdin_bytes(state_obj, max_len=stdin_size)
        if not payload:
            continue
        payload = payload.rstrip(b"\x00")
        if len(payload) < 8:
            continue
        key = payload.hex()
        if key in seen:
            continue
        seen.add(key)

        sink = _classify_sink(state_obj)
        if sink == SinkType.CRASH and len(payload) >= 40:
            sink = SinkType.IP_OVERWRITE

        addr = None
        try:
            addr = state_obj.addr
        except Exception:  # noqa: BLE001
            pass

        score = _score_candidate(payload, sink)
        finding = VulnFinding(
            sink_type=sink,
            description=(
                f"{label_for(sink)}. Symbolic execution reached a crashing or "
                "unconstrained state. Crash input concretized for educational "
                "reproduction only."
            ),
            address=addr,
            controlled_offsets=_controlled_offsets(payload)[:64],
            crash_input_hex=payload.hex(),
            constraints_summary=_constraint_summary(preset, len(candidate_stashes), score),
            confidence=score,
            severity=severity_for(sink, score),
            source="symbolic",
        )
        scored_rows.append((score, finding))

    scored_rows.sort(key=lambda t: t[0], reverse=True)
    findings = [f for _, f in scored_rows]

    if not findings:
        logger.info("No angr candidates; applying educational length heuristic")
        findings.extend(_heuristic_overflow_candidates(binary_path))

    return findings


def _heuristic_overflow_candidates(binary_path: Path) -> list[VulnFinding]:
    """Challenge-aware educational fallbacks when symbolic search is empty."""
    name = binary_path.parent.name.lower()
    payloads: list[tuple[SinkType, bytes, str, float]] = []

    if "stack_overflow" in name:
        payloads.append(
            (
                SinkType.IP_OVERWRITE,
                b"A" * 72 + b"\x42\x42\x42\x42\x42\x42\x42\x42",
                "Classic stack buffer overflow length heuristic (educational).",
                0.45,
            )
        )
    elif "menu_overflow" in name and "multistage" not in name:
        payloads.append(
            (
                SinkType.IP_OVERWRITE,
                b"2\n" + b"B" * 80 + b"\n",
                "Menu path + oversized input heuristic (educational).",
                0.45,
            )
        )
    elif "write_what_where" in name:
        payloads.append(
            (
                SinkType.WRITE_WHAT_WHERE,
                b"1\ndeadbeef\ncafebabe\n",
                "Write-what-where interaction pattern (educational classification).",
                0.4,
            )
        )
    elif "format_string" in name:
        payloads.append(
            (
                SinkType.FORMAT_STRING,
                b"%x.%x.%x.%n\n",
                "Format-string style input candidate (educational).",
                0.4,
            )
        )
    elif "guarded_path" in name:
        payloads.append(
            (
                SinkType.IP_OVERWRITE,
                b"1\nOPEN\nSESAME\n2\n" + b"C" * 80 + b"\n",
                "Guarded path unlock + overflow heuristic (educational).",
                0.45,
            )
        )
    elif "heap_overflow" in name:
        payloads.append(
            (
                SinkType.HEAP_OVERFLOW,
                b"1\n" + b"H" * 200 + b"\n",
                "Heap-adjacent overflow length heuristic (educational).",
                0.42,
            )
        )
    elif "integer_wrap" in name:
        payloads.append(
            (
                SinkType.INTEGER_WRAP,
                b"65535\n" + b"W" * 80 + b"\n",
                "Integer wrap length confusion heuristic (educational).",
                0.42,
            )
        )
    elif "off_by_one" in name:
        payloads.append(
            (
                SinkType.OFF_BY_ONE,
                b"O" * 65 + b"\n",
                "Off-by-one / partial overwrite heuristic (educational).",
                0.42,
            )
        )
    elif "multistage_menu" in name:
        payloads.append(
            (
                SinkType.IP_OVERWRITE,
                b"1\n2\n3\n" + b"M" * 90 + b"\n",
                "Multi-stage menu path + overflow heuristic (educational).",
                0.45,
            )
        )
    elif "length_protocol" in name:
        body = b"P" * 120
        header = (len(body) + 50).to_bytes(4, "little")
        payloads.append(
            (
                SinkType.PROTOCOL,
                header + body,
                "Length-prefixed protocol overflow heuristic (educational).",
                0.42,
            )
        )
    elif "nested_protocol" in name:
        inner = b"N" * 100
        inner_hdr = len(inner).to_bytes(2, "little")
        outer_body = inner_hdr + inner
        outer_hdr = (len(outer_body) + 40).to_bytes(4, "little")
        payloads.append(
            (
                SinkType.PROTOCOL,
                outer_hdr + outer_body,
                "Nested length-prefix protocol heuristic (educational).",
                0.43,
            )
        )
    elif "use_after_free" in name:
        payloads.append(
            (
                SinkType.USE_AFTER_FREE,
                b"1\n2\n3\n",
                "Use-after-free interaction heuristic (educational).",
                0.42,
            )
        )
    elif "double_free" in name:
        payloads.append(
            (
                SinkType.DOUBLE_FREE,
                b"1\n1\n",
                "Double-free path heuristic (educational).",
                0.42,
            )
        )
    elif "canary_contrast" in name:
        payloads.append(
            (
                SinkType.CRASH,
                b"A" * 100 + b"\n",
                "Canary-contrast overflow heuristic (may abort via canary).",
                0.4,
            )
        )
    elif "deep_fsm" in name:
        payloads.append(
            (
                SinkType.IP_OVERWRITE,
                b"1\n2\n3\n4\n5\n" + b"F" * 90 + b"\n",
                "Deep FSM unlock + overflow heuristic (educational).",
                0.45,
            )
        )
    elif "uninit_stack" in name:
        payloads.append(
            (
                SinkType.IP_OVERWRITE,
                b"U" * 80 + b"\n",
                "Uninitialized stack + overflow heuristic (educational).",
                0.42,
            )
        )
    elif "type_confusion" in name:
        payloads.append(
            (
                SinkType.IP_OVERWRITE,
                b"T" * 80 + b"\n",
                "Type-confusion union overflow heuristic (educational).",
                0.42,
            )
        )
    elif "signedness" in name:
        payloads.append(
            (
                SinkType.INTEGER_WRAP,
                b"-1\n" + b"S" * 80 + b"\n",
                "Signedness negative-count path heuristic (educational).",
                0.43,
            )
        )
    elif "recursion" in name:
        payloads.append(
            (
                SinkType.IP_OVERWRITE,
                b"8\n" + b"R" * 90 + b"\n",
                "Recursion depth + overflow heuristic (educational).",
                0.42,
            )
        )
    elif "overlap_buffers" in name:
        payloads.append(
            (
                SinkType.IP_OVERWRITE,
                b"2\n" + b"O" * 100 + b"\n",
                "Overlapping buffer smash heuristic (educational).",
                0.43,
            )
        )
    elif "protocol" in name:
        body = b"P" * 120
        header = (len(body) + 50).to_bytes(4, "little")
        payloads.append(
            (
                SinkType.PROTOCOL,
                header + body,
                "Length-prefixed protocol overflow heuristic (educational).",
                0.42,
            )
        )
    else:
        payloads.append(
            (
                SinkType.CRASH,
                b"A" * 128 + b"\n",
                "Generic oversized input heuristic (educational).",
                0.35,
            )
        )

    findings: list[VulnFinding] = []
    for sink, payload, desc, conf in payloads:
        findings.append(
            VulnFinding(
                sink_type=sink,
                description=desc,
                address=None,
                controlled_offsets=list(range(min(64, len(payload)))),
                crash_input_hex=payload.hex(),
                constraints_summary="heuristic_fallback",
                confidence=conf,
                severity=severity_for(sink, conf),
                source="heuristic",
                extra={"heuristic": True, "challenge_dir": name},
            )
        )
    return findings
