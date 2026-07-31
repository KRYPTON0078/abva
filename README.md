# Autonomous Binary Vulnerability Agent (ABVA)

Industrial-minded **educational** pipeline with **multi-platform deploy** (Docker / Podman / Linux native / WSL2): sandboxed analysis, audit logs, integrity manifests, CFG/taint/baselines, symbolic+RL discovery, crash reproduction — **no weaponized exploits**.

## Highlights

- Path sandbox + resource clamps + JSONL audit
- Challenge integrity manifests (`abva manifest` / `verify-manifest`)
- `abva doctor --deploy` / `abva runtime` platform matrix
- Suite **C1–C20**
- Concurrent batch workers (clamped)
- Scripts: `run_docker.sh` / `.ps1`, `run_podman.sh`, `bootstrap.sh` / `.ps1`
