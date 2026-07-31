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
    mitigation_matrix,
    taint_section,
)
from abva.repro import write_demo_crash_script, write_repro_json


def render_markdown(
    result: AnalysisResult, expected_sinks: list[str] | None = None
) -> str:
    p = result.triage.protections
    findings_md = "\n".join(
        finding_block(f, i + 1) for i, f in enumerate(result.findings)
    ) or "_No findings._"
    dangerous = ", ".join(result.triage.dangerous_imports) or "(none)"
    sections = ", ".join(
        f"{s.name}:{s.size}" for s in result.triage.sections
    ) or "(none)"

    return f"""# ABVA Educational Report — `{result.challenge}`

{ethics_banner()}
## Binary triage

| Field | Value |
| --- | --- |
| Path | `{result.triage.path}` |
| Arch | {result.triage.arch} / {result.triage.bits}-bit |
| Entry | {hex(result.triage.entry) if result.triage.entry else "n/a"} |
| NX | {p.nx} |
| PIE | {p.pie} |
| Canary | {p.canary} |
| RELRO | {p.relro} |
| Symbols | {result.triage.has_symbols} |
| Dangerous imports | {dangerous} |
| Key sections | {sections} |
| Corpus mutants | {result.corpus_size} |

### Notes

{chr(10).join(f"- {n}" for n in result.triage.notes) or "- (none)"}

## Findings

{findings_md}

## Crash reproduction

| Field | Value |
| --- | --- |
| Repro OK | {result.repro_ok} |
| Signal | {result.repro_signal} |
| Exit code | {result.repro_exit_code} |
| Triage only | {result.triage_only} |

Artifacts in this directory:

- `crash.bin` / `crash.txt` — input that attempts to trigger the crash
- `finding.json` — machine-readable summary
- `repro.json` — attempt records
- `demo_crash.py` — safe helper that only feeds the crash input
- `corpus/` — optional educational mutants (when enabled)

{cfg_section(result)}
{taint_section(result)}
{baseline_section(result)}
{mitigation_matrix(p)}

{expected_compare(result, expected_sinks)}

## How ABVA found this

ABVA combines ELF triage, CFG notes, educational taint annotations, angr-based
symbolic exploration (with heuristics), optional RL navigation, comparative
baselines, and sandboxed crash replay.

---
