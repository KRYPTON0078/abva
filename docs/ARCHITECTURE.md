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
