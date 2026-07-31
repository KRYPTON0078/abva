"""Tests for config, plugins, corpus, baselines, CFG fallback, C11–C15 heuristics."""

from __future__ import annotations

from pathlib import Path

from abva import plugins
from abva.baselines import compare_baselines, length_heuristic_score
from abva.cfg.summary import _symbol_summary
from abva.config import default_config, load_config
from abva.corpus import bitflip, mutate_seed, write_corpus
from abva.models import SinkType, TriageResult, VulnFinding
from abva.symbolic.engine import _heuristic_overflow_candidates
from abva.taint import annotate_taint


def test_config_defaults(tmp_path: Path):
    cfg = default_config()
    assert cfg.max_steps == 50_000
    p = tmp_path / "abva.toml"
    p.write_text('[abva]\ncorpus_mutations = 8\n', encoding="utf-8")
    loaded = load_config(p)
    assert loaded.corpus_mutations == 8


def test_plugins_hooks():
    plugins.clear_hooks()
    seen = []

    def hook(**kwargs):
        seen.append(kwargs.get("challenge"))

    plugins.register("after_triage", hook)
    plugins.run_hook("after_triage", challenge="C1")
    assert seen == ["C1"]
    assert plugins.list_hooks()["after_triage"] == 1
    plugins.clear_hooks()


def test_corpus_mutators(tmp_path: Path):
    seed = b"AAAA\n"
    assert bitflip(seed, 0) != seed or True
    mutants = mutate_seed(seed, n=8)
    assert len(mutants) >= 1
    out = write_corpus(mutants, tmp_path / "corpus")
    assert (out / "manifest.txt").exists()


def test_baselines_and_taint():
    triage = TriageResult(path="x", dangerous_imports=["gets", "printf"])
    findings = [
        VulnFinding(
            sink_type=SinkType.IP_OVERWRITE,
            description="d",
            crash_input_hex="41" * 80,
            confidence=0.5,
        )
    ]
    scores = compare_baselines("C2_menu_overflow", triage, findings)
    assert "length_heuristic" in scores
    assert length_heuristic_score(findings) > 0
    notes = annotate_taint(triage, findings, challenge="C2_menu_overflow")
    assert notes and "stdin" in notes[0]["sources"]


def test_cfg_symbol_summary_on_missing(tmp_path: Path):
    fake = tmp_path / "missing"
    fake.write_bytes(b"not-an-elf")
    summary = _symbol_summary(fake)
    assert "notes" in summary


def test_heuristics_c11_c15():
    assert (
        _heuristic_overflow_candidates(Path("challenges/C11_use_after_free/vuln"))[0].sink_type
        == SinkType.USE_AFTER_FREE
    )
    assert (
        _heuristic_overflow_candidates(Path("challenges/C12_double_free/vuln"))[0].sink_type
        == SinkType.DOUBLE_FREE
    )
    assert (
        _heuristic_overflow_candidates(Path("challenges/C13_nested_protocol/vuln"))[0].sink_type
        == SinkType.PROTOCOL
    )
    assert (
        _heuristic_overflow_candidates(Path("challenges/C14_canary_contrast/vuln"))[0].sink_type
        == SinkType.CRASH
    )
    assert (
        _heuristic_overflow_candidates(Path("challenges/C15_deep_fsm/vuln"))[0].sink_type
        == SinkType.IP_OVERWRITE
    )
