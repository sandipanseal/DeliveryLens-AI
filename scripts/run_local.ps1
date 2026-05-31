param(
  [switch]$Setup,
  [int]$Port = 8000
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".env")) {
  Copy-Item ".env.example" ".env"
}

if ($Setup -and -not (Test-Path ".venv")) {
  python -m venv .venv
}

$python = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
  throw "Virtual environment missing. Run: .\scripts\run_local.ps1 -Setup"
}

if ($Setup) {
  & $python -m pip install --upgrade pip
  & $python -m pip install -r requirements-dev.txt
}

& $python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port $Port
