$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$dist = Join-Path $root "dist"
$packageDir = Join-Path $dist "lambda-package"
$zipPath = Join-Path $dist "lambda-package.zip"

if (-not $packageDir.StartsWith($root, [System.StringComparison]::OrdinalIgnoreCase)) {
  throw "Refusing to modify a package directory outside the repository."
}

if (Test-Path $packageDir) {
  Remove-Item -LiteralPath $packageDir -Recurse -Force
}
if (Test-Path $zipPath) {
  Remove-Item -LiteralPath $zipPath -Force
}

New-Item -ItemType Directory -Path $packageDir -Force | Out-Null
python -m pip install -r (Join-Path $root "requirements.txt") --target $packageDir
Copy-Item -LiteralPath (Join-Path $root "backend") -Destination $packageDir -Recurse
Copy-Item -LiteralPath (Join-Path $root "frontend") -Destination $packageDir -Recurse
Copy-Item -LiteralPath (Join-Path $root "data") -Destination $packageDir -Recurse
Compress-Archive -Path (Join-Path $packageDir "*") -DestinationPath $zipPath
Write-Host "Created $zipPath"

