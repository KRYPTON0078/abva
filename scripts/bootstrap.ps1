# Bootstrap host venv on Windows (light deps; use Docker for ELF analysis).
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Write-Error "python not found" }
