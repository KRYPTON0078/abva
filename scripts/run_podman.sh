#!/usr/bin/env bash
# Run ABVA via Podman Compose with rootless overrides.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p out models
if ! command -v podman >/dev/null 2>&1; then
  echo "podman not found" >&2
