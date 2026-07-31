#!/usr/bin/env bash
# Cross-platform helper: run ABVA via Docker Compose.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p out models
if ! command -v docker >/dev/null 2>&1; then
  echo "docker not found; install Docker Desktop / Engine" >&2
