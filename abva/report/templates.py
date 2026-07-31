"""Markdown fragment templates for educational reports."""

from __future__ import annotations

from abva.models import AnalysisResult, Protections, VulnFinding
from abva.symbolic.sinks import label_for


def ethics_banner() -> str:
    return (
        "> **Ethics:** This report is for educational vulnerability discovery and crash\n"
        "> reproduction inside a controlled sandbox. ABVA does **not** generate ROP chains,\n"
        "> shellcode, or weaponized exploit scripts.\n"
    )


def mitigation_matrix(p: Protections) -> str:
    rows = [
        ("NX / DEP", "yes" if p.nx else "no", "Blocks executing injected stack/heap bytes as code"),
        ("PIE", "yes" if p.pie else "no", "Randomizes code/data base at load time"),
        ("Canary", "yes" if p.canary else "no", "Detects overwritten return addresses before return"),
        ("RELRO", p.relro, "Hardens GOT against some write-what-where patterns"),
        ("ASLR", "OS-level", p.aslr_note),
    ]
    lines = [
        "## Mitigation matrix (defensive learning)",
        "",
        "| Mitigation | Present in binary | Why it matters |",
        "| --- | --- | --- |",
    ]
    for name, present, why in rows:
        lines.append(f"| {name} | {present} | {why} |")
    return "\n".join(lines)


def finding_block(f: VulnFinding, idx: int) -> str:
    offsets = ", ".join(str(o) for o in f.controlled_offsets[:24]) or "(none listed)"
    return f"""### Finding {idx}: `{f.sink_type.value}` — {label_for(f.sink_type)}

- **Severity:** {f.severity.value}
- **Source:** {f.source}
- **Confidence:** {f.confidence:.2f}
- **Address:** {hex(f.address) if f.address is not None else "n/a"}
- **Controlled offsets (sample):** {offsets}
- **Constraints:** {f.constraints_summary or "n/a"}
- **Description:** {f.description.replace("|", "\\|")}
"""


def expected_compare(result: AnalysisResult, expected_sinks: list[str] | None) -> str:
    if not expected_sinks:
        return ""
    got = sorted({f.sink_type.value for f in result.findings})
    hit = sorted(set(expected_sinks) & set(got))
    miss = sorted(set(expected_sinks) - set(got))
    return f"""## Compare to expected.json

- **Expected sinks:** {', '.join(expected_sinks) or '(none)'}
- **Detected sinks:** {', '.join(got) or '(none)'}
- **Hits:** {', '.join(hit) or '(none)'}
- **Misses:** {', '.join(miss) or '(none)'}
"""


def cfg_section(result: AnalysisResult) -> str:
    cfg = result.cfg_summary or {}
    if not cfg:
        return ""
    funcs = cfg.get("functions") or []
    sample = ", ".join(f.get("name", "?") for f in funcs[:12]) or "(none)"
    return f"""## CFG summary

- **Engine:** {cfg.get('engine', 'n/a')}
- **Nodes / edges:** {cfg.get('node_count', 0)} / {cfg.get('edge_count', 0)}
- **Sample functions:** {sample}
"""


def taint_section(result: AnalysisResult) -> str:
    notes = result.taint_notes or []
    if not notes:
        return ""
    lines = ["## Taint notes (educational)", ""]
    for n in notes[:8]:
        lines.append(f"- {n.get('narrative', '')}")
    return "\n".join(lines) + "\n"


def baseline_section(result: AnalysisResult) -> str:
    scores = result.baseline_scores or {}
    if not scores:
        return ""
    rows = "\n".join(f"| {k} | {v} |" for k, v in scores.items())
    return f"""## Baseline comparison

| Detector | Score |
| --- | --- |
{rows}
"""
