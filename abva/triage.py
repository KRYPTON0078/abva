"""ELF triage: architecture, protections, sections, and dangerous imports."""

from __future__ import annotations

from pathlib import Path

from elftools.elf.elffile import ELFFile
