"""Sink taxonomy helpers for educational classification."""

from __future__ import annotations

from abva.models import Severity, SinkType

DANGEROUS_FUNCS = (
    "gets",
    "strcpy",
    "strcat",
    "sprintf",
    "vsprintf",
    "scanf",
    "printf",
    "fprintf",
    "read",
    "memcpy",
    "free",
)

SINK_LABELS: dict[SinkType, str] = {
    SinkType.IP_OVERWRITE: "Instruction-pointer overwrite candidate",
    SinkType.WRITE_WHAT_WHERE: "Write-what-where style candidate",
    SinkType.FORMAT_STRING: "Format-string influenced sink",
    SinkType.HEAP_OVERFLOW: "Heap-adjacent overflow candidate",
    SinkType.INTEGER_WRAP: "Integer wrap / length confusion",
    SinkType.OFF_BY_ONE: "Off-by-one / partial overwrite",
    SinkType.PROTOCOL: "Length-prefixed protocol parsing bug",
    SinkType.USE_AFTER_FREE: "Use-after-free toy candidate",
    SinkType.DOUBLE_FREE: "Double-free educational candidate",
    SinkType.CRASH: "Generic crash candidate",
    SinkType.UNKNOWN: "Unclassified",
}


def label_for(sink: SinkType) -> str:
    return SINK_LABELS.get(sink, SINK_LABELS[SinkType.UNKNOWN])


def severity_for(sink: SinkType, confidence: float) -> Severity:
    """Map sink + confidence to an educational severity band."""
    base = {
        SinkType.IP_OVERWRITE: Severity.HIGH,
        SinkType.WRITE_WHAT_WHERE: Severity.HIGH,
        SinkType.FORMAT_STRING: Severity.MEDIUM,
        SinkType.HEAP_OVERFLOW: Severity.HIGH,
        SinkType.INTEGER_WRAP: Severity.MEDIUM,
        SinkType.OFF_BY_ONE: Severity.MEDIUM,
        SinkType.PROTOCOL: Severity.MEDIUM,
        SinkType.USE_AFTER_FREE: Severity.HIGH,
        SinkType.DOUBLE_FREE: Severity.HIGH,
        SinkType.CRASH: Severity.LOW,
        SinkType.UNKNOWN: Severity.INFO,
    }.get(sink, Severity.INFO)
    if confidence >= 0.75 and base == Severity.MEDIUM:
        return Severity.HIGH
    if confidence < 0.35 and base in (Severity.HIGH, Severity.CRITICAL):
        return Severity.MEDIUM
    return base


def parse_sink(name: str) -> SinkType:
    key = name.strip().lower().replace("-", "_")
    try:
        return SinkType(key)
    except ValueError:
        return SinkType.UNKNOWN
