"""Educational taint annotations: stdin → sink labels for reports."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from abva.models import TriageResult, VulnFinding
from abva.symbolic.sinks import label_for


def annotate_taint(
    triage: TriageResult,
    findings: list[VulnFinding],
    challenge: str = "",
) -> list[dict[str, Any]]:
    """Produce educational taint notes (not a full DIFT engine)."""
    notes: list[dict[str, Any]] = []
    sources = ["stdin"]
    if any(x in (challenge or "").lower() for x in ("protocol", "length")):
        sources.append("length_prefix")

    for f in findings:
        sinks = [label_for(f.sink_type), f.sink_type.value]
        for imp in triage.dangerous_imports:
            sinks.append(imp)
        notes.append(
            {
                "sources": sources,
                "sinks": sorted(set(sinks)),
                "finding_sink": f.sink_type.value,
                "confidence": f.confidence,
                "narrative": (
                    f"Educational taint: attacker-controlled {', '.join(sources)} "
                    f"may reach {f.sink_type.value} "
                    f"({label_for(f.sink_type)})."
                ),
            }
        )

    if not notes and triage.dangerous_imports:
        notes.append(
            {
                "sources": ["stdin"],
                "sinks": list(triage.dangerous_imports),
                "finding_sink": "unknown",
                "confidence": 0.2,
                "narrative": (
                    "No findings yet; dangerous imports suggest possible sinks: "
                    + ", ".join(triage.dangerous_imports)
                ),
            }
        )
    return notes


def taint_from_binary(binary_path: str | Path, findings: list[VulnFinding]) -> list[dict[str, Any]]:
    from abva.triage import triage_elf

    path = Path(binary_path)
    triage = triage_elf(path)
    return annotate_taint(triage, findings, challenge=path.parent.name)
