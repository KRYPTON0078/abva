"""ABVA command-line interface."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from abva import __version__

app = typer.Typer(
    name="abva",
    help="Autonomous Binary Vulnerability Agent — educational discovery & crash repro.",
    add_completion=False,
)
console = Console()


def _setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


@app.callback()
def main(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Debug logging"),
) -> None:
    _setup_logging(verbose)


@app.command("version")
def version_cmd() -> None:
    """Print ABVA version."""
    console.print(f"abva {__version__}")


@app.command("triage")
def triage_cmd(
    challenge: Path = typer.Argument(..., help="Challenge directory or ELF path"),
) -> None:
    """ELF triage only (protections, sections, dangerous imports)."""
    from abva.pipeline import resolve_challenge
    from abva.triage import triage_elf

    _, binary = resolve_challenge(challenge)
    result = triage_elf(binary)
    console.print_json(data=result.model_dump(mode="json"))


@app.command("analyze")
def analyze_cmd(
    challenge: Path = typer.Argument(..., help="Challenge directory or ELF path"),
    output: Path = typer.Option(Path("out"), "--output", "-o", help="Output root"),
    use_rl: bool = typer.Option(False, "--rl", help="Enable RL assist for navigation"),
    rl_timesteps: int = typer.Option(2000, "--rl-timesteps", help="PPO timesteps"),
    skip_repro: bool = typer.Option(False, "--skip-repro", help="Skip crash replay"),
    triage_only: bool = typer.Option(
        False, "--triage-only", help="Skip symbolic/RL/repro; triage+report stub"
    ),
    build_corpus: bool = typer.Option(
        False, "--corpus", help="Write educational input mutants under out/.../corpus"
    ),
) -> None:
    """Triage + symbolic (optional RL) + crash repro + educational report."""
    from abva.pipeline import analyze_challenge

    result = analyze_challenge(
        challenge,
        output_root=output,
        use_rl=use_rl,
        rl_timesteps=rl_timesteps,
        skip_repro=skip_repro,
        triage_only=triage_only,
        build_corpus=build_corpus,
    )
    table = Table(title=f"ABVA analysis: {result.challenge}")
    table.add_column("Field")
    table.add_column("Value")
    table.add_row("Findings", str(len(result.findings)))
    table.add_row(
        "Top sink",
        result.findings[0].sink_type.value if result.findings else "none",
    )
    table.add_row("Repro crashed", str(result.repro_ok))
    table.add_row("CFG nodes", str((result.cfg_summary or {}).get("node_count", "")))
    table.add_row("Corpus", str(result.corpus_size))
    table.add_row("Output", result.output_dir or "")
    if result.metrics:
        table.add_row("Total ms", str(result.metrics.get("total_ms", "")))
    console.print(table)
    console.print(
        "[dim]Educational only — no ROP/shellcode/weaponized exploits generated.[/dim]"
    )


@app.command("batch")
def batch_cmd(
    challenges: Path = typer.Option(Path("challenges"), "--challenges"),
    output: Path = typer.Option(Path("out"), "--output", "-o"),
    use_rl: bool = typer.Option(False, "--rl"),
    skip_repro: bool = typer.Option(False, "--skip-repro"),
    triage_only: bool = typer.Option(False, "--triage-only"),
) -> None:
    """Analyze all challenges under a root directory."""
    from abva.pipeline import batch_analyze

    results = batch_analyze(
        challenges,
        output_root=output,
        use_rl=use_rl,
        skip_repro=skip_repro,
        triage_only=triage_only,
    )
    table = Table(title="ABVA batch")
    table.add_column("Challenge")
    table.add_column("Findings")
    table.add_column("Repro")
    for r in results:
        table.add_row(r.challenge, str(len(r.findings)), str(r.repro_ok))
    console.print(table)


@app.command("train-rl")
def train_rl_cmd(
    challenge: Path = typer.Argument(..., help="Challenge directory or ELF path"),
    timesteps: int = typer.Option(5000, "--timesteps", "-t"),
    model_dir: Path = typer.Option(Path("models"), "--model-dir"),
) -> None:
    """Train a PPO agent to navigate menu/state challenge I/O."""
    from abva.pipeline import resolve_challenge
    from abva.rl.train import train_menu_agent

    _, binary = resolve_challenge(challenge)
    path = train_menu_agent(binary, total_timesteps=timesteps, model_dir=model_dir)
    console.print(f"[green]Saved model:[/green] {path}")


@app.command("report")
def report_cmd(
    finding_json: Path = typer.Argument(..., help="Path to finding.json to re-render"),
    output: Optional[Path] = typer.Option(None, "--output", "-o"),
) -> None:
    """Re-render REPORT.md from an existing finding.json."""
    from abva.models import AnalysisResult
    from abva.report.writer import write_reports

    data = json.loads(finding_json.read_text(encoding="utf-8"))
    result = AnalysisResult.model_validate(data)
    out = output or finding_json.parent
    write_reports(result, out)
    console.print(f"[green]Wrote report to[/green] {out}")


@app.command("eval")
def eval_cmd(
    challenges_root: Path = typer.Option(
        Path("challenges"), "--challenges", help="Challenges root"
    ),
    output: Path = typer.Option(Path("out"), "--output", "-o"),
) -> None:
    """Score the curated suite against expected.json manifests."""
    from abva.eval_suite import run_eval
    from rich.table import Table as RTable

    summary = run_eval(challenges_root, output)
    table = RTable(title="ABVA eval")
    table.add_column("Challenge")
    table.add_column("Detected")
    table.add_column("Repro")
    table.add_column("Sinks")
    for row in summary.get("results", []):
        table.add_row(
            row.get("challenge", ""),
            str(row.get("detected")),
            str(row.get("repro")),
            ",".join(row.get("got_sinks", [])),
        )
    console.print(table)
    console.print(
        f"detect_rate={summary.get('detect_rate')} "
        f"repro_rate={summary.get('repro_rate')} "
        f"pass={summary.get('pass_threshold')}"
    )


@app.command("cfg")
def cfg_cmd(
    challenge: Path = typer.Argument(..., help="Challenge directory or ELF path"),
) -> None:
    """Print educational CFG / symbol summary."""
    from abva.cfg import summarize_cfg
    from abva.pipeline import resolve_challenge

    _, binary = resolve_challenge(challenge)
    console.print_json(data=summarize_cfg(binary))


@app.command("corpus")
def corpus_cmd(
    challenge: Path = typer.Argument(..., help="Challenge directory or ELF path"),
    output: Path = typer.Option(Path("out"), "--output", "-o"),
    mutations: int = typer.Option(32, "--mutations", "-n"),
) -> None:
    """Build educational mutant corpus from heuristic/symbolic seed input."""
    from abva.config import load_config
    from abva.corpus import mutate_seed, write_corpus
    from abva.pipeline import analyze_challenge

    cfg = load_config()
    cfg.corpus_mutations = mutations
    result = analyze_challenge(
        challenge, output_root=output, skip_repro=True, build_corpus=True, cfg=cfg
    )
    console.print(
        f"[green]Corpus size[/green] {result.corpus_size} under {result.output_dir}/corpus"
    )


@app.command("compare")
def compare_cmd(
    challenge: Path = typer.Argument(..., help="Challenge directory or ELF path"),
) -> None:
    """Compare ABVA confidence against simple educational baselines."""
    from abva.baselines import compare_baselines
    from abva.pipeline import analyze_challenge

    result = analyze_challenge(challenge, skip_repro=True)
    scores = result.baseline_scores or compare_baselines(
        result.challenge, result.triage, result.findings
    )
    console.print_json(data=scores)


@app.command("doctor")
def doctor_cmd(
    deploy: bool = typer.Option(
        True, "--deploy/--no-deploy", help="Include multi-platform deploy matrix"
    ),
) -> None:
    """Industrial readiness / environment health checks."""
    from abva.health import doctor

    report = doctor(include_deploy=deploy)
    console.print_json(data=report)
    raise typer.Exit(code=0 if report.get("ok") else 1)


@app.command("runtime")
def runtime_cmd() -> None:
    """Print recommended deploy runtime and invocation hint for this host."""
    from abva.platform import deploy_matrix, detect_platform

    info = detect_platform()
    console.print_json(data={"platform": deploy_matrix(info), "hint": info.invoke_hint})


@app.command("manifest")
def manifest_cmd(
    challenges: Path = typer.Option(Path("challenges"), "--challenges"),
    output: Path = typer.Option(Path("challenges/MANIFEST.sha256.json"), "--output", "-o"),
) -> None:
    """Write SHA-256 integrity manifest for challenge sources/binaries."""
    from abva.security.integrity import write_manifest

    path = write_manifest(challenges, output)
    console.print(f"[green]Wrote manifest[/green] {path}")


@app.command("verify-manifest")
def verify_manifest_cmd(
    challenges: Path = typer.Option(Path("challenges"), "--challenges"),
    manifest: Path = typer.Option(Path("challenges/MANIFEST.sha256.json"), "--manifest", "-m"),
) -> None:
    """Verify challenge tree against integrity manifest."""
    from abva.security.integrity import verify_manifest

    result = verify_manifest(challenges, manifest)
    console.print_json(data=result)
    raise typer.Exit(code=0 if result.get("ok") else 2)


if __name__ == "__main__":
    app()
