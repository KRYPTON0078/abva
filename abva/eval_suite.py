"""Evaluate ABVA against challenge expected.json manifests."""

from __future__ import annotations

import json
from pathlib import Path


def run_eval(challenges_root: Path, output_root: Path) -> dict:
    from abva.pipeline import analyze_challenge

    challenges_root = Path(challenges_root)
    output_root = Path(output_root)
    eval_dir = output_root / "eval"
    eval_dir.mkdir(parents=True, exist_ok=True)

    results = []
    detected = 0
    repro_ok = 0
    sink_hits = 0
    sink_expected = 0

    dirs = sorted(
        p
        for p in challenges_root.iterdir()
        if p.is_dir() and (p / "expected.json").exists()
    )
    for challenge_dir in dirs:
        expected = json.loads((challenge_dir / "expected.json").read_text(encoding="utf-8"))
        want_sinks = set(expected.get("sink_types", []))
        sink_expected += len(want_sinks)
        try:
            analysis = analyze_challenge(challenge_dir, output_root=output_root)
        except FileNotFoundError as exc:
            results.append(
                {
                    "challenge": challenge_dir.name,
                    "error": str(exc),
                    "detected": False,
                    "repro": False,
                    "sink_overlap": [],
                    "baselines": {},
                    "cfg_nodes": 0,
                }
            )
            continue

        got_sinks = {f.sink_type.value for f in analysis.findings}
        overlap = sorted(want_sinks & got_sinks)
        sink_hits += len(overlap)
        hit = bool(overlap) or (
            bool(analysis.findings) and expected.get("accept_any_finding", False)
        )
        if hit:
            detected += 1
        if analysis.repro_ok:
            repro_ok += 1
        elif expected.get("repro_optional", False):
            repro_ok += 1

        results.append(
            {
                "challenge": challenge_dir.name,
                "expected_sinks": sorted(want_sinks),
                "got_sinks": sorted(got_sinks),
                "sink_overlap": overlap,
                "detected": hit,
                "repro": analysis.repro_ok,
                "baselines": analysis.baseline_scores,
                "cfg_nodes": (analysis.cfg_summary or {}).get("node_count", 0),
                "scorecard": {
                    "detect": 1 if hit else 0,
                    "repro": 1 if analysis.repro_ok else 0,
                    "confidence": max((f.confidence for f in analysis.findings), default=0.0),
                    "baseline_abva": (analysis.baseline_scores or {}).get(
                        "abva_top_confidence", 0.0
                    ),
                },
            }
        )

    total = len(dirs) or 1
    summary = {
        "total": len(dirs),
        "detected": detected,
        "repro_ok": repro_ok,
        "detect_rate": detected / total,
        "repro_rate": repro_ok / total,
        "sink_hit_rate": (sink_hits / sink_expected) if sink_expected else 0.0,
        "pass_threshold": detected >= max(1, int(0.8 * len(dirs))),
        "results": results,
    }

    (eval_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (eval_dir / "summary.html").write_text(_html_summary(summary), encoding="utf-8")
    (eval_dir / "scorecard.md").write_text(_md_scorecard(summary), encoding="utf-8")
    return summary


def _bar(value: float, width: int = 10) -> str:
    filled = int(round(max(0.0, min(1.0, value)) * width))
    return "#" * filled + "-" * (width - filled)


def _md_scorecard(summary: dict) -> str:
    lines = [
        "# ABVA suite scorecard",
        "",
        f"- detect_rate: {summary.get('detect_rate')} `{_bar(float(summary.get('detect_rate') or 0))}`",
        f"- repro_rate: {summary.get('repro_rate')} `{_bar(float(summary.get('repro_rate') or 0))}`",
        f"- sink_hit_rate: {summary.get('sink_hit_rate')} `{_bar(float(summary.get('sink_hit_rate') or 0))}`",
        "",
        "| Challenge | Detect | Repro | Conf | CFG nodes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in summary.get("results", []):
        sc = r.get("scorecard") or {}
        lines.append(
            f"| {r.get('challenge','')} | {sc.get('detect')} | {sc.get('repro')} | "
            f"{sc.get('confidence', 0):.2f} | {r.get('cfg_nodes', 0)} |"
        )
    lines.append("")
    lines.append("_Educational only — no weaponized exploits._")
    return "\n".join(lines) + "\n"


def _html_summary(summary: dict) -> str:
    rows = []
    for r in summary.get("results", []):
        rows.append(
            "<tr>"
            f"<td>{r.get('challenge','')}</td>"
            f"<td>{r.get('detected')}</td>"
            f"<td>{r.get('repro')}</td>"
            f"<td>{', '.join(r.get('got_sinks', []))}</td>"
            "</tr>"
        )
    body = "\n".join(rows)
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>ABVA eval</title></head>
<body>
<h1>ABVA evaluation</h1>
<p>detect_rate={summary.get('detect_rate')} repro_rate={summary.get('repro_rate')}
sink_hit_rate={summary.get('sink_hit_rate')} pass={summary.get('pass_threshold')}</p>
<table border="1" cellpadding="6">
<tr><th>Challenge</th><th>Detected</th><th>Repro</th><th>Sinks</th></tr>
{body}
</table>
<p>Educational only — no weaponized exploits.</p>
</body></html>
"""
