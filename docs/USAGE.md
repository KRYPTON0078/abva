# Usage

## Docker

```bash
docker compose build
docker compose run --rm abva analyze challenges/C1_stack_overflow
docker compose run --rm abva analyze challenges/C15_deep_fsm --corpus
docker compose run --rm abva cfg challenges/C9_multistage_menu
docker compose run --rm abva compare challenges/C2_menu_overflow
docker compose run --rm abva corpus challenges/C1_stack_overflow -n 16
docker compose run --rm abva eval
```

## CLI map

| Command | Purpose |
| --- | --- |
| `abva triage` | Protections / imports |
| `abva analyze` | Full pipeline |
| `abva analyze --corpus` | Also write mutant corpus |
