"""Shared data models for ABVA findings and triage results."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class SinkType(str, Enum):
    IP_OVERWRITE = "ip_overwrite"
    WRITE_WHAT_WHERE = "write_what_where"
    FORMAT_STRING = "format_string"
    HEAP_OVERFLOW = "heap_overflow"
    INTEGER_WRAP = "integer_wrap"
    OFF_BY_ONE = "off_by_one"
    PROTOCOL = "protocol"
    USE_AFTER_FREE = "use_after_free"
    DOUBLE_FREE = "double_free"
    CRASH = "crash"
    UNKNOWN = "unknown"


class Severity(str, Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Protections(BaseModel):
    nx: bool = False
    pie: bool = False
    canary: bool = False
    relro: str = "none"  # none | partial | full
    aslr_note: str = "ASLR is a runtime OS setting; not encoded in the ELF"


class SectionInfo(BaseModel):
    name: str
    size: int = 0
    addr: int = 0


class TriageResult(BaseModel):
    path: str
    arch: str = "unknown"
    bits: int = 0
    entry: int | None = None
    protections: Protections = Field(default_factory=Protections)
    has_symbols: bool = False
    dangerous_imports: list[str] = Field(default_factory=list)
    sections: list[SectionInfo] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class VulnFinding(BaseModel):
    sink_type: SinkType
    description: str
    address: int | None = None
    controlled_offsets: list[int] = Field(default_factory=list)
    crash_input_hex: str | None = None
    constraints_summary: str | None = None
    confidence: float = 0.0
    severity: Severity = Severity.MEDIUM
    source: str = "symbolic"  # symbolic | rl | hybrid | heuristic
    extra: dict[str, Any] = Field(default_factory=dict)


class AnalysisResult(BaseModel):
    challenge: str
    triage: TriageResult
    findings: list[VulnFinding] = Field(default_factory=list)
    repro_ok: bool = False
    repro_signal: int | None = None
    repro_exit_code: int | None = None
    repro_records: list[dict[str, Any]] = Field(default_factory=list)
    metrics: dict[str, Any] = Field(default_factory=dict)
    cfg_summary: dict[str, Any] = Field(default_factory=dict)
    taint_notes: list[dict[str, Any]] = Field(default_factory=list)
    baseline_scores: dict[str, Any] = Field(default_factory=dict)
    corpus_size: int = 0
    output_dir: str | None = None
    triage_only: bool = False
