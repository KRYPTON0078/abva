# Advanced ABVA subsystems

## CFG notes (`abva cfg`)

Lightweight control-flow / function summaries:

1. Symbol table fallback (always available with `pyelftools`)
2. Optional `angr` CFGFast when installed (Docker image)

Used in reports as educational structure context — not a decompiler.

## Taint notes

`abva/taint` attaches stdin → sink narratives for each finding. This is a
**teaching annotation layer**, not a full dynamic information-flow tracker.

## Corpus mutators (`abva corpus`)

Deterministic bitflip / insert / havoc mutants from a seed crash input.
Purpose: expand crash-candidate coverage for sandbox replay experiments.
**Not** an exploit generator.

## Baselines (`abva compare`)

Simple comparative detectors for portfolio tables:

- length heuristic
- dangerous-import count
- menu-depth score
- ABVA top confidence + deltas

## Config + plugins

- `abva.toml` / `abva.config.load_config`
- Hooks: `after_triage`, `after_symbolic`, `after_cfg`, `before_report`

Register with `abva.plugins.register("after_triage", fn)`.
