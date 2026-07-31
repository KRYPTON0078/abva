"""ELF triage: architecture, protections, sections, and dangerous imports."""

from __future__ import annotations

from pathlib import Path

from elftools.elf.elffile import ELFFile
from elftools.elf.sections import SymbolTableSection

from abva.models import Protections, SectionInfo, TriageResult
from abva.symbolic.sinks import DANGEROUS_FUNCS


def _detect_relro(elf: ELFFile) -> str:
    """Return none | partial | full based on GNU_RELRO and BIND_NOW."""
    has_relro = False
    for seg in elf.iter_segments():
        if seg["p_type"] == "PT_GNU_RELRO":
            has_relro = True
            break
