# Bootstrap host venv on Windows (light deps; use Docker for ELF analysis).
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Write-Error "python not found" }
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\pip.exe install pydantic typer rich pyelftools gymnasium numpy pytest
& .\.venv\Scripts\pip.exe install -e ".[dev]" -ErrorAction SilentlyContinue
Write-Host "Bootstrap complete. Activate: .\.venv\Scripts\Activate.ps1"
Write-Host "For ELF analysis on Windows use: .\scripts\run_docker.ps1 analyze challenges/C1_stack_overflow"
&\.venv\Scripts\python.exe -c "from abva.platform import deploy_matrix; import json; print(json.dumps(deploy_matrix(), indent=2))"
