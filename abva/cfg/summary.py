"""CFG / call-graph summaries for educational reports."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from elftools.elf.elffile import ELFFile
from elftools.elf.sections import SymbolTableSection

logger = logging.getLogger(__name__)


def summarize_cfg(binary_path: str | Path) -> dict[str, Any]:
    """Build a lightweight CFG/call summary; prefer angr CFGFast, fallback to symbols."""
    path = Path(binary_path).resolve()
    summary: dict[str, Any] = {
        "binary": str(path),
        "engine": "symbols",
        "functions": [],
        "node_count": 0,
        "edge_count": 0,
        "notes": [],
    }
    summary.update(_symbol_summary(path))
    angr_summary = _angr_cfg(path)
    if angr_summary:
        summary.update(angr_summary)
        summary["binary"] = str(path)
    return summary


def _symbol_summary(path: Path) -> dict[str, Any]:
    funcs: list[dict[str, Any]] = []
    try:
        with path.open("rb") as f:
            elf = ELFFile(f)
            for section in elf.iter_sections():
                if not isinstance(section, SymbolTableSection):
                    continue
                for sym in section.iter_symbols():
                    if sym["st_info"]["type"] != "STT_FUNC":
                        continue
                    name = sym.name or ""
                    if not name or name.startswith("$"):
                        continue
                    funcs.append(
                        {
                            "name": name,
                            "addr": int(sym["st_value"]),
                            "size": int(sym["st_size"]),
                        }
                    )
    except Exception as exc:  # noqa: BLE001
        return {
            "functions": [],
            "node_count": 0,
            "edge_count": 0,
            "notes": [f"symbol summary failed: {exc}"],
            "engine": "symbols",
        }
    seen: set[str] = set()
    uniq: list[dict[str, Any]] = []
    for fn in funcs:
        if fn["name"] in seen:
            continue
        seen.add(fn["name"])
        uniq.append(fn)
    return {
        "functions": uniq[:64],
        "node_count": len(uniq),
        "edge_count": max(0, len(uniq) - 1),
        "notes": ["Symbol-derived function list (educational CFG fallback)."],
        "engine": "symbols",
    }


def _angr_cfg(path: Path) -> dict[str, Any] | None:
    try:
        import angr

        proj = angr.Project(str(path), auto_load_libs=False)
        cfg = proj.analyses.CFGFast(normalize=True)
        nodes = len(cfg.graph.nodes())
        edges = len(cfg.graph.edges())
        funcs = []
        for addr, func in list(cfg.kb.functions.items())[:48]:
            funcs.append({"name": func.name, "addr": int(addr), "size": int(func.size)})
        return {
            "engine": "angr_cfgfast",
            "node_count": nodes,
            "edge_count": edges,
            "functions": funcs,
            "notes": ["angr CFGFast summary (educational)."],
        }
    except Exception as exc:  # noqa: BLE001
        logger.info("angr CFG unavailable: %s", exc)
        return None
