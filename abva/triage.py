"""ELF triage: architecture, protections, sections, and dangerous imports."""

from __future__ import annotations

from pathlib import Path

from elftools.elf.elffile import ELFFile
from elftools.elf.sections import SymbolTableSection

from abva.models import Protections, SectionInfo, TriageResult
from abva.symbolic.sinks import DANGEROUS_FUNCS


