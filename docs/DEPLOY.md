# Multi-platform deployment

ABVA analyzes **Linux ELF** challenges. Deploy paths differ by host OS.

## Recommended matrix

| Host | Primary path | Notes |
| --- | --- | --- |
| Windows | Docker Desktop + `scripts/run_docker.ps1` | Do **not** exec `challenges/*/vuln` on Win32 |
| Windows | WSL2 Ubuntu | Treat as Linux; Docker Engine or native `make` |
| macOS | Docker Desktop / Colima | `./scripts/run_docker.sh` |
| macOS | Podman machine | `./scripts/run_podman.sh` |
| Linux | Native | `scripts/bootstrap.sh` + `make -C challenges all` |
| Linux | Container | Docker or Podman compose (network none) |

## Quick commands

```bash
# Detect recommended runtime
abva runtime
abva doctor --deploy

# Docker
./scripts/run_docker.sh analyze challenges/C1_stack_overflow
# Windows PowerShell
.\scripts\run_docker.ps1 analyze challenges/C1_stack_overflow

# Podman
./scripts/run_podman.sh eval

# Host bootstrap (no ELF exec required for unit tests)
./scripts/bootstrap.sh          # Unix/WSL
.\scripts\bootstrap.ps1         # Windows

make docker-build
make doctor
```

## Compose profiles

`docker-compose.yml` defines profiles `default`, `analyze`, `eval`, `shell`.
Podman: `-f docker-compose.yml -f compose.podman.yml`.

## Dev container

Open the repo in Cursor/VS Code with [`.devcontainer/devcontainer.json`](../.devcontainer/devcontainer.json).

## Security

Sandbox: `network_mode: none`, dropped caps, read-only root, non-root user.
See [SECURITY.md](SECURITY.md).
