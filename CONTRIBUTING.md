# Contributing

Thanks for interest in ABVA.

## Scope

Improvements should stay within **educational vulnerability discovery**:

- Better triage / symbolic heuristics / RL navigation
- Clearer reports and docs
- Additional intentional CTF challenges under `challenges/`

Please do **not** contribute ROP builders, shellcode engines, or weaponized exploit generators.

## Dev loop

```bash
docker compose build
docker compose run --rm abva analyze challenges/C1_stack_overflow
pytest   # host-side unit tests (lightweight deps)
```

## Pull requests

1. Keep changes focused
2. Add/adjust tests when behavior changes
3. Update docs if CLI or architecture shifts
