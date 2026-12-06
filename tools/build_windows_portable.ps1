param(
    [string]$PythonExe = "python"
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$distRoot = Join-Path $repoRoot "dist\Toughening-PC-Windows"
$runtimeDir = Join-Path $distRoot "runtime"
$sitePackages = Join-Path $runtimeDir "Lib\site-packages"
$pythonVersion = "3.13.14"
$embedUrl = "https://www.python.org/ftp/python/$pythonVersion/python-$pythonVersion-embed-amd64.zip"
$embedZip = Join-Path $env:TEMP "python-$pythonVersion-embed-amd64.zip"
$archive = Join-Path $repoRoot "dist\Toughening-PC-Windows-x64.zip"

$hostVersion = & $PythonExe -c "import platform, struct; print(platform.python_version() + ' ' + str(struct.calcsize('P') * 8))"
if ($LASTEXITCODE -ne 0) {
    throw "A build Python interpreter is required. Install CPython $pythonVersion x64 or pass -PythonExe."
}
if ($hostVersion.Trim() -ne "$pythonVersion 64") {
    throw "Build Python must be CPython $pythonVersion x64; found '$($hostVersion.Trim())'."
}

if (Test-Path $distRoot) { Remove-Item $distRoot -Recurse -Force }
New-Item -ItemType Directory -Force -Path $sitePackages | Out-Null

Write-Host "Downloading official CPython $pythonVersion x64 embeddable runtime..."
Invoke-WebRequest -Uri $embedUrl -OutFile $embedZip
Expand-Archive -Path $embedZip -DestinationPath $runtimeDir -Force
New-Item -ItemType Directory -Force -Path $sitePackages | Out-Null

Write-Host "Installing the fully pinned runtime dependency set..."
& $PythonExe -m pip install `
    --disable-pip-version-check `
    --no-input `
    --only-binary=:all: `
    --no-deps `
    --target $sitePackages `
    -r (Join-Path $repoRoot "pc\requirements-runtime.txt")
if ($LASTEXITCODE -ne 0) { throw "Installing pinned runtime dependencies failed." }

Get-ChildItem $sitePackages -Directory -Recurse |
    Where-Object { $_.Name -in @("test", "tests", "testing", "_tests") } |
    Sort-Object { $_.FullName.Length } -Descending |
    Remove-Item -Recurse -Force

$pth = Join-Path $runtimeDir "python313._pth"
if (-not (Test-Path $pth)) { throw "Expected Python path configuration was not found: $pth" }
@"
python313.zip
.
..
Lib\site-packages
"@ | Set-Content -Path $pth -Encoding ASCII

$packagePc = Join-Path $distRoot "pc"
New-Item -ItemType Directory -Force -Path $packagePc | Out-Null
foreach ($module in @("admin.py", "backup.py", "config.py", "db.py", "history.py", "reports.py", "server.py", "storage.py")) {
    Copy-Item (Join-Path $repoRoot "pc\$module") $packagePc
}
Copy-Item (Join-Path $repoRoot "pc\static") $packagePc -Recurse
Copy-Item (Join-Path $repoRoot "pc\START-TOUGHENING.bat") $distRoot
Copy-Item (Join-Path $repoRoot "pc\README.md") (Join-Path $distRoot "PC-README.md")

$license = Join-Path $runtimeDir "LICENSE.txt"
if (-not (Test-Path $license)) {
    $license = Join-Path $runtimeDir "LICENSE"
}
if (-not (Test-Path $license)) {
    Write-Warning "The official runtime ZIP did not contain a root Python license file."
}

Write-Host "Verifying imports and native runtime components..."
Push-Location $distRoot
try {
    & (Join-Path $runtimeDir "python.exe") -c "import struct, sys; assert sys.version_info[:3] == (3, 13, 14); assert struct.calcsize('P') == 8; assert len(sys.path) == 4, sys.path; import annotated_types, anyio, click, colorama, fastapi, h11, httptools, idna, pydantic, pydantic_core._pydantic_core, dotenv, yaml, starlette, typing_extensions, typing_inspection, uvicorn, watchfiles, websockets; import pc.admin, pc.backup, pc.config, pc.db, pc.history, pc.reports, pc.storage, pc.server; print('CPython 3.13.14 x64 portable imports OK')"
    if ($LASTEXITCODE -ne 0) { throw "Bundled runtime import verification failed." }
}
finally { Pop-Location }

Get-ChildItem $distRoot -Directory -Filter "__pycache__" -Recurse |
    Remove-Item -Recurse -Force
Get-ChildItem $distRoot -File -Filter "*.pyc" -Recurse |
    Remove-Item -Force

if (Test-Path $archive) { Remove-Item $archive -Force }
Compress-Archive -Path (Join-Path $distRoot "*") -DestinationPath $archive -CompressionLevel Optimal
Write-Host "Portable package created: $archive"
