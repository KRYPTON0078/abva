# Autonomous Binary Vulnerability Agent (ABVA)

Industrial-minded **educational** pipeline with **multi-platform deploy** (Docker / Podman / Linux native / WSL2): sandboxed analysis, audit logs, integrity manifests, CFG/taint/baselines, symbolic+RL discovery, crash reproduction — **no weaponized exploits**.

## Highlights

- Path sandbox + resource clamps + JSONL audit
- Challenge integrity manifests (`abva manifest` / `verify-manifest`)
- `abva doctor --deploy` / `abva runtime` platform matrix
- Suite **C1–C20**
- Concurrent batch workers (clamped)
- Scripts: `run_docker.sh` / `.ps1`, `run_podman.sh`, `bootstrap.sh` / `.ps1`

```bash
abva runtime
./scripts/run_docker.sh doctor
./scripts/run_docker.sh analyze challenges/C1_stack_overflow
# Windows: .\scripts\run_docker.ps1 analyze challenges/C1_stack_overflow
```

Docs: [DEPLOY](docs/DEPLOY.md) · [SECURITY](docs/SECURITY.md) · [ADVANCED](docs/ADVANCED.md) · [USAGE](docs/USAGE.md) · [ETHICS](docs/ETHICS.md)

## License

MIT — see [LICENSE](LICENSE).
