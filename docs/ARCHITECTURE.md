# ABVA Architecture

## Modules

| Module | Path | Role |
| --- | --- | --- |
| Platform | `abva/platform/` | OS detect + deploy runtime recommendation |
| Health | `abva/health.py` | Doctor checks + deploy matrix |
| Security | `abva/security/` | Sandbox, audit, limits, integrity, schema |
| Triage | `abva/triage.py` | ELF metadata, protections, sections, dangerous imports |
| CFG | `abva/cfg/` | Symbol / angr CFG summaries |
| Taint | `abva/taint/` | Educational stdin→sink notes |
| Corpus | `abva/corpus/` | Deterministic crash-candidate mutants |
| Baselines | `abva/baselines/` | Comparative detector scores |
| Config | `abva/config.py` | `abva.toml` settings |
| Plugins | `abva/plugins.py` | Pipeline hooks |
| Symbolic | `abva/symbolic/` | angr + presets + sink taxonomy + heuristics |
| RL | `abva/rl/` | Gymnasium env, curriculum, PPO |
| Repro | `abva/repro.py` | stdin replay with retries |
| Report | `abva/report/` | Markdown/JSON educational artifacts |
| Pipeline | `abva/pipeline.py` | Orchestration |
| Eval | `abva/eval_suite.py` | expected.json scoring + scorecard |
| CLI | `abva/cli.py` | Typer entrypoint |

## Data flow

```text
ELF → Triage → Symbolic → CFG/Taint/Baselines → optional RL/Corpus → Repro → Report
         ↘ plugins hooks at triage / symbolic / cfg / before_report
```

## Sandbox / deploy
