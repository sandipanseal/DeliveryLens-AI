$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$parent = Split-Path -Parent $root
$zipPath = Join-Path $parent "DeliveryLens-AI.zip"

if (Test-Path $zipPath) {
  Remove-Item -LiteralPath $zipPath -Force
}

$items = Get-ChildItem -LiteralPath $root -Force |
  Where-Object { $_.Name -notin @(".venv", ".env", "dist", ".terraform") }

Compress-Archive -Path $items.FullName -DestinationPath $zipPath
Write-Host "Created $zipPath"

