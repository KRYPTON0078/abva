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
    bind_now = False
    dynamic = elf.get_section_by_name(".dynamic")
    if dynamic is not None:
        for tag in dynamic.iter_tags():
            if tag.entry.d_tag in ("DT_BIND_NOW", "DT_FLAGS"):
                if tag.entry.d_tag == "DT_BIND_NOW":
                    bind_now = True
                elif hasattr(tag, "entry") and getattr(tag.entry, "d_val", 0) & 0x8:
                    bind_now = True
    if has_relro and bind_now:
        return "full"
    if has_relro:
        return "partial"
    return "none"


def _iter_symbol_names(elf: ELFFile) -> list[str]:
    names: list[str] = []
    for section in elf.iter_sections():
        if not isinstance(section, SymbolTableSection):
            continue
        for sym in section.iter_symbols():
            if sym.name:
                names.append(sym.name)
    return names


def _has_canary(names: list[str]) -> bool:
    return any(n in ("__stack_chk_fail", "__stack_chk_guard") for n in names)


def _has_nx(elf: ELFFile) -> bool:
    for seg in elf.iter_segments():
        if seg["p_type"] == "PT_GNU_STACK":
            return (seg["p_flags"] & 1) == 0
    return True


def _section_infos(elf: ELFFile) -> list[SectionInfo]:
    out: list[SectionInfo] = []
    for section in elf.iter_sections():
        name = section.name or ""
        if not name or name.startswith("\x00"):
            continue
        if name in (".text", ".data", ".bss", ".rodata", ".plt", ".got", ".got.plt"):
            out.append(
                SectionInfo(
                    name=name,
                    size=int(section["sh_size"]),
                    addr=int(section["sh_addr"]),
                )
            )
    return out


def _dangerous_imports(names: list[str]) -> list[str]:
    found = sorted({n for n in names if n in DANGEROUS_FUNCS})
    return found


def triage_elf(path: str | Path) -> TriageResult:
    """Inspect an ELF and return protection / metadata triage."""
    path = Path(path).resolve()
    notes: list[str] = []

    if not path.is_file():
        raise FileNotFoundError(f"Binary not found: {path}")

    with path.open("rb") as f:
        elf = ELFFile(f)
        arch = elf.get_machine_arch()
        bits = elf.elfclass
        entry = elf.header["e_entry"]
        pie = elf.header["e_type"] == "ET_DYN"
        names = _iter_symbol_names(elf)
        nx = _has_nx(elf)
        canary = _has_canary(names)
        relro = _detect_relro(elf)
        has_symbols = elf.get_section_by_name(".symtab") is not None
        sections = _section_infos(elf)
        dangerous = _dangerous_imports(names)

        if pie:
            notes.append("PIE enabled — addresses are relative at load time")
        if canary:
            notes.append("Stack canary detected (__stack_chk_fail)")
        if not nx:
            notes.append("Executable stack (NX disabled) — educational only")
        if dangerous:
            notes.append("Dangerous imports/symbols: " + ", ".join(dangerous))
        for sec in sections:
            if sec.name == ".text" and sec.size:
                notes.append(f".text size={sec.size} @ {hex(sec.addr)}")

        protections = Protections(
            nx=nx,
            pie=pie,
            canary=canary,
            relro=relro,
        )

        return TriageResult(
            path=str(path),
            arch=str(arch),
            bits=int(bits),
            entry=int(entry),
            protections=protections,
            has_symbols=has_symbols,
            dangerous_imports=dangerous,
            sections=sections,
            notes=notes,
        )
