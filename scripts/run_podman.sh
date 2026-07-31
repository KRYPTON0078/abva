#!/usr/bin/env bash
# Run ABVA via Podman Compose with rootless overrides.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p out models
if ! command -v podman >/dev/null 2>&1; then
  echo "podman not found" >&2
  exit 1
fi
COMPOSE=(podman compose -f docker-compose.yml -f compose.podman.yml)
if [[ $# -eq 0 ]]; then
  "${COMPOSE[@]}" run --rm abva --help
else
  "${COMPOSE[@]}" run --rm abva "$@"
fi
