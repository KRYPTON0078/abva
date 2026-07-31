"""End-to-end analysis pipeline with industrial sandboxing and audit."""

from __future__ import annotations

import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from abva import plugins
from abva.baselines import compare_baselines
from abva.cfg import summarize_cfg
from abva.config import AbvaConfig, load_config
from abva.corpus import mutate_seed, write_corpus
from abva.metrics import RunMetrics
from abva.models import AnalysisResult, SinkType, TriageResult, VulnFinding
from abva.report.writer import write_reports
from abva.repro import reproduce_crash
from abva.security.audit import get_audit
from abva.security.limits import DEFAULT_LIMITS
from abva.security.sandbox import SandboxError, assert_challenge_path, assert_under
from abva.security.schema import validate_analysis_dict
from abva.symbolic.engine import SymbolicEngine
from abva.taint import annotate_taint
from abva.triage import triage_elf

logger = logging.getLogger(__name__)


def resolve_challenge(
    challenge_path: str | Path, enforce_sandbox: bool = True
) -> tuple[str, Path]:
    """Return (challenge_name, binary_path) for a challenge dir or ELF path."""
    path = Path(challenge_path).resolve()
    if enforce_sandbox:
        assert_challenge_path(path)
    if path.is_dir():
        binary = path / "vuln"
        name = path.name
    else:
        binary = path
        name = path.parent.name if path.parent.name else path.stem
    if enforce_sandbox:
        assert_challenge_path(binary if binary.exists() else path)
    return name, binary


def load_expected_sinks(challenge_dir: Path) -> list[str] | None:
    expected = challenge_dir / "expected.json"
    if not expected.is_file():
        return None
    data = json.loads(expected.read_text(encoding="utf-8"))
    return list(data.get("sink_types", []))


def analyze_challenge(
    challenge_path: str | Path,
    output_root: str | Path | None = None,
    use_rl: bool = False,
    rl_timesteps: int | None = None,
    skip_repro: bool = False,
    triage_only: bool = False,
    cfg: AbvaConfig | None = None,
    build_corpus: bool = False,
) -> AnalysisResult:
    """Run the educational analysis pipeline on one challenge binary."""
    cfg = cfg or load_config()
    audit = get_audit(cfg.audit_log)
    name, binary = resolve_challenge(challenge_path, enforce_sandbox=cfg.enforce_sandbox)
    metrics = RunMetrics()
    out_root = Path(output_root or cfg.output_root)
    if cfg.enforce_sandbox:
        # Allow creating out/ under repo; assert parent after mkdir
        out_root.mkdir(parents=True, exist_ok=True)
        assert_under(out_root)

    audit.emit("analyze_start", challenge=name, binary=str(binary))

    if not binary.is_file():
        audit.emit("analyze_error", challenge=name, error="missing_binary")
        raise FileNotFoundError(
            f"Challenge binary missing: {binary}. Build with `make -C challenges` "
            "(inside Docker)."
        )

    logger.info("Analyzing %s (%s)", name, binary)
    t0 = time.monotonic()
    triage = triage_elf(binary)
    metrics.mark("triage", t0)
    plugins.run_hook("after_triage", triage=triage, challenge=name)

    if triage_only:
        result = AnalysisResult(
            challenge=name,
            triage=triage,
            findings=[],
            triage_only=True,
            metrics=metrics.as_dict(),
        )
        out_dir = out_root / name
        plugins.run_hook("before_report", result=result)
        write_reports(result, out_dir, expected_sinks=load_expected_sinks(binary.parent))
        result.output_dir = str(out_dir.resolve())
        audit.emit("analyze_done", challenge=name, triage_only=True)
        return result

    t0 = time.monotonic()
    engine = SymbolicEngine(
        binary,
        max_steps=cfg.max_steps,
        timeout_sec=cfg.symbolic_timeout_sec,
        stdin_size=cfg.stdin_size,
    )
    findings = engine.explore()
    metrics.mark("symbolic", t0)
    plugins.run_hook("after_symbolic", findings=findings, challenge=name)

    steps = rl_timesteps if rl_timesteps is not None else cfg.rl_timesteps
    if use_rl:
        t0 = time.monotonic()
        findings.extend(_rl_assist(binary, name, steps))
        metrics.mark("rl", t0)

    # Bound crash payload size
    for f in findings:
        if f.crash_input_hex and len(f.crash_input_hex) // 2 > DEFAULT_LIMITS.max_crash_input_bytes:
            f.crash_input_hex = f.crash_input_hex[: DEFAULT_LIMITS.max_crash_input_bytes * 2]
            f.extra["truncated_payload"] = True

    result = AnalysisResult(challenge=name, triage=triage, findings=findings)
    metrics.findings = len(findings)

    if cfg.enable_cfg:
        result.cfg_summary = summarize_cfg(binary)
        plugins.run_hook("after_cfg", cfg_summary=result.cfg_summary)
        metrics_extra = {
            "cfg_nodes": result.cfg_summary.get("node_count", 0),
            "cfg_edges": result.cfg_summary.get("edge_count", 0),
            "cfg_engine": result.cfg_summary.get("engine"),
        }
    else:
        metrics_extra = {}

    if cfg.enable_taint:
        result.taint_notes = annotate_taint(triage, findings, challenge=name)

    if cfg.enable_baselines:
        result.baseline_scores = compare_baselines(name, triage, findings)

    if findings and not skip_repro:
        t0 = time.monotonic()
        payload = bytes.fromhex(findings[0].crash_input_hex or "")
        repro = reproduce_crash(
            binary,
            payload,
            timeout_sec=cfg.repro_timeout_sec,
            retries=cfg.repro_retries,
        )
        result.repro_ok = repro.ok and repro.crashed
        result.repro_signal = repro.signal_num
        result.repro_exit_code = repro.exit_code
        result.repro_records = [repro.to_dict()]
        metrics.repro_ok = result.repro_ok
        metrics.mark("repro", t0)
        if not repro.ok:
            logger.warning("Repro issue: %s", repro.stderr[:200])
            metrics.errors.append(repro.stderr[:200])

    out_dir = out_root / name
    if (build_corpus or cfg.enable_corpus) and findings and findings[0].crash_input_hex:
        seed = bytes.fromhex(findings[0].crash_input_hex)
        mutants = mutate_seed(seed, n=cfg.corpus_mutations)
        write_corpus(mutants, out_dir / "corpus")
        result.corpus_size = len(mutants)

    t0 = time.monotonic()
    plugins.run_hook("before_report", result=result)
    result.metrics = {**metrics.as_dict(), **metrics_extra, "corpus_size": result.corpus_size}
    validate_analysis_dict(result.model_dump(mode="json"))
    write_reports(result, out_dir, expected_sinks=load_expected_sinks(binary.parent))
    metrics.mark("report", t0)
    result.output_dir = str(out_dir.resolve())
    audit.emit(
        "analyze_done",
        challenge=name,
        findings=len(result.findings),
        repro_ok=result.repro_ok,
    )
    return result


def batch_analyze(
    challenges_root: str | Path,
    output_root: str | Path | None = None,
    use_rl: bool = False,
    skip_repro: bool = False,
    triage_only: bool = False,
    cfg: AbvaConfig | None = None,
) -> list[AnalysisResult]:
    cfg = cfg or load_config()
    root = Path(challenges_root)
    if cfg.enforce_sandbox:
        assert_challenge_path(root)
    dirs = sorted(p for p in root.iterdir() if p.is_dir() and (p / "vuln.c").exists())
    results: list[AnalysisResult] = []

    def _one(d: Path) -> AnalysisResult:
        try:
            return analyze_challenge(
                d,
                output_root=output_root,
                use_rl=use_rl,
                skip_repro=skip_repro,
                triage_only=triage_only,
                cfg=cfg,
            )
        except (FileNotFoundError, SandboxError) as exc:
            logger.warning("%s", exc)
            return AnalysisResult(
                challenge=d.name,
                triage=TriageResult(path=str(d / "vuln")),
                findings=[],
                metrics={"error": str(exc)},
            )

    workers = cfg.batch_workers
    if workers <= 1 or len(dirs) <= 1:
        return [_one(d) for d in dirs]

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futs = {pool.submit(_one, d): d for d in dirs}
        by_name: dict[str, AnalysisResult] = {}
        for fut in as_completed(futs):
            res = fut.result()
            by_name[res.challenge] = res
    return [by_name[d.name] for d in dirs if d.name in by_name]


def _rl_assist(binary: Path, name: str, timesteps: int) -> list[VulnFinding]:
    try:
        from abva.rl.train import rollout_policy, train_menu_agent

        model_path = train_menu_agent(binary, total_timesteps=timesteps)
        transcript = rollout_policy(binary, model_path)
        if not transcript:
            return []
        return [
            VulnFinding(
                sink_type=SinkType.CRASH,
                description=(
                    "RL policy produced an interaction transcript intended to "
                    "reach a vulnerable menu/state path (educational)."
                ),
                crash_input_hex=transcript.hex(),
                constraints_summary=f"rl_timesteps={timesteps}",
                confidence=0.35,
                source="rl",
                extra={"model": str(model_path)},
            )
        ]
    except Exception as exc:  # noqa: BLE001
        logger.warning("RL assist skipped: %s", exc)
        return []
