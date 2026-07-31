# Run ABVA via Docker Compose on Windows (PowerShell).
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
New-Item -ItemType Directory -Force -Path out, models | Out-Null
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
  Write-Error "docker not found; install Docker Desktop or use WSL2"
}
if ($args.Count -eq 0) {
  docker compose run --rm abva --help
} else {
  docker compose run --rm abva @args
}
