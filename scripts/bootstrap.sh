#!/usr/bin/env bash
# Bootstrap host venv + light deps (Linux/macOS/WSL). Challenge build optional.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PYTHON="${PYTHON:-python3.11}"
if ! command -v "$PYTHON" >/dev/null 2>&1; then
  PYTHON=python3
fi
"$PYTHON" -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]" || pip install pydantic typer rich pyelftools gymnasium numpy pytest
if [[ "${ABVA_BUILD_CHALLENGES:-0}" == "1" ]] && command -v make >/dev/null 2>&1; then
  make -C challenges all || true
fi
echo "Bootstrap complete. Activate: source .venv/bin/activate"
abva doctor --deploy || true
