$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$distRoot = Join-Path $repoRoot "dist\Toughening-PC-Windows"
$runtimeDir = Join-Path $distRoot "runtime"
$pythonVersion = "3.13.14"
$embedUrl = "https://www.python.org/ftp/python/$pythonVersion/python-$pythonVersion-embed-amd64.zip"
$embedZip = Join-Path $env:TEMP "python-$pythonVersion-embed-amd64.zip"

if (Test-Path $distRoot) { Remove-Item $distRoot -Recurse -Force }
New-Item -ItemType Directory -Force -Path $runtimeDir | Out-Null

Write-Host "Downloading official Python $pythonVersion embeddable runtime..."
Invoke-WebRequest -Uri $embedUrl -OutFile $embedZip
Expand-Archive -Path $embedZip -DestinationPath $runtimeDir -Force

Write-Host "Installing pinned runtime dependencies into the portable runtime..."
python -m pip install --disable-pip-version-check --only-binary=:all: --target (Join-Path $runtimeDir "Lib\site-packages") -r (Join-Path $repoRoot "pc\requirements-runtime.txt")

$pth = Join-Path $runtimeDir "python313._pth"
if (-not (Test-Path $pth)) { throw "Expected Python path configuration was not found: $pth" }
$pthContent = @"
python313.zip
.
Lib\site-packages
import site
"@
Set-Content -Path $pth -Value $pthContent -Encoding ASCII

Copy-Item (Join-Path $repoRoot "pc") (Join-Path $distRoot "pc") -Recurse
Remove-Item (Join-Path $distRoot "pc\venv") -Recurse -Force -ErrorAction SilentlyContinue
Copy-Item (Join-Path $repoRoot "pc\START-TOUGHENING.bat") $distRoot
Copy-Item (Join-Path $repoRoot "README.md") $distRoot
Copy-Item (Join-Path $repoRoot "pc\README.md") (Join-Path $distRoot "PC-README.md")

Write-Host "Verifying the bundled runtime and application imports..."
Push-Location $distRoot
try {
    & (Join-Path $runtimeDir "python.exe") -c "import fastapi, uvicorn, websockets; import pc.server; print('Portable runtime OK')"
    if ($LASTEXITCODE -ne 0) { throw "Portable runtime import verification failed." }
}
finally { Pop-Location }

$archive = Join-Path $repoRoot "dist\Toughening-PC-Windows-x64.zip"
if (Test-Path $archive) { Remove-Item $archive -Force }
Compress-Archive -Path (Join-Path $distRoot "*") -DestinationPath $archive -CompressionLevel Optimal
Write-Host "Portable package created: $archive"
