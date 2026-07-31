#!/usr/bin/env bash
# Bootstrap host venv + light deps (Linux/macOS/WSL). Challenge build optional.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PYTHON="${PYTHON:-python3.11}"
