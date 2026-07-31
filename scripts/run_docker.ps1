# Run ABVA via Docker Compose on Windows (PowerShell).
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
New-Item -ItemType Directory -Force -Path out, models | Out-Null
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
