param(
    [Parameter(Mandatory = $true)]
    [string]$ArchivePath
)

$ErrorActionPreference = "Stop"
$archive = (Resolve-Path $ArchivePath).Path
$testRoot = Join-Path $env:TEMP "Toughening portable smoke $PID"
$appRoot = Join-Path $testRoot "Toughening-PC-Windows"
$runtime = Join-Path $appRoot "runtime\python.exe"
$launcher = Join-Path $appRoot "START-TOUGHENING.bat"
$dataRoot = Join-Path $testRoot "Local AppData\Toughening"
$stdout = Join-Path $testRoot "server.stdout.log"
$stderr = Join-Path $testRoot "server.stderr.log"
$listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 0)
$listener.Start()
$testPort = $listener.LocalEndpoint.Port
$listener.Stop()
$baseUrl = "http://127.0.0.1:$testPort"
$webSocketUrl = "ws://127.0.0.1:$testPort/ws/gui"
$login = "admin"
$password = "PortableSmokeSecret"
$launchProcess = $null
$serverProcessId = $null
$oldDataDir = $env:TOUGHENING_DATA_DIR
$oldAdminPassword = $env:TOUGHENING_ADMIN_DEFAULT_PASS
$oldPort = $env:TOUGHENING_PORT

function Assert-True([bool]$Condition, [string]$Message) {
    if (-not $Condition) { throw $Message }
}

function Start-PortableServer {
    $script:launchProcess = Start-Process `
        -FilePath $env:ComSpec `
        -ArgumentList @("/d", "/c", "`"$script:launcher`"") `
        -WorkingDirectory $script:appRoot `
        -PassThru `
        -WindowStyle Hidden `
        -RedirectStandardOutput $script:stdout `
        -RedirectStandardError $script:stderr

    $deadline = (Get-Date).AddSeconds(45)
    while ((Get-Date) -lt $deadline) {
        $child = Get-CimInstance Win32_Process -Filter "ParentProcessId = $($script:launchProcess.Id)" |
            Where-Object { $_.ExecutablePath -and $_.ExecutablePath -ieq $script:runtime } |
            Select-Object -First 1
        if ($child) { $script:serverProcessId = [int]$child.ProcessId }

        try {
            $health = Invoke-RestMethod -Uri "$script:baseUrl/health" -TimeoutSec 2
            if ($health.status -eq "ok") { return }
        }
        catch {
            Start-Sleep -Milliseconds 500
        }
        if ($script:launchProcess.HasExited) {
            throw "Launcher exited unexpectedly. See $script:stdout and $script:stderr."
        }
    }
    throw "Bundled server did not become ready. See $script:stdout and $script:stderr."
}

function Stop-PortableServer {
    $runtimePath = [System.IO.Path]::GetFullPath($script:runtime)
    $processIds = @()
    if ($script:serverProcessId) { $processIds += [int]$script:serverProcessId }
    $listeners = Get-NetTCPConnection -LocalPort $script:testPort -State Listen -ErrorAction SilentlyContinue
    foreach ($connection in $listeners) {
        $processIds += [int]$connection.OwningProcess
    }

    $deadline = (Get-Date).AddSeconds(10)
    do {
        $children = Get-CimInstance Win32_Process |
            Where-Object { $_.ExecutablePath -and $_.ExecutablePath -ieq $runtimePath }
        foreach ($child in $children) {
            $processIds += [int]$child.ProcessId
        }
        $processIds = @($processIds | Select-Object -Unique)
        foreach ($processId in $processIds) {
            if (Get-Process -Id $processId -ErrorAction SilentlyContinue) {
                Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
            }
        }
        $remaining = @($processIds | Where-Object { Get-Process -Id $_ -ErrorAction SilentlyContinue })
        if ($remaining.Count -eq 0 -and $children.Count -eq 0) { break }
        Start-Sleep -Milliseconds 250
    } while ((Get-Date) -lt $deadline)

    $remaining = Get-CimInstance Win32_Process |
        Where-Object { $_.ExecutablePath -and $_.ExecutablePath -ieq $runtimePath }
    if ($remaining) {
        throw "Could not stop bundled server process(es): $($remaining.ProcessId -join ', ')."
    }
    if ($script:launchProcess -and -not $script:launchProcess.HasExited) {
        Stop-Process -Id $script:launchProcess.Id -Force
    }
    Start-Sleep -Seconds 1
    $script:serverProcessId = $null
    $script:launchProcess = $null
}

try {
    if (Test-Path $testRoot) { Remove-Item $testRoot -Recurse -Force }
    New-Item -ItemType Directory -Force -Path $testRoot | Out-Null
    Expand-Archive -Path $archive -DestinationPath $appRoot

    Assert-True (Test-Path $runtime) "The ZIP is missing runtime\python.exe."
    Assert-True (Test-Path $launcher) "The ZIP is missing START-TOUGHENING.bat."
    Assert-True (Test-Path (Join-Path $appRoot "pc\static\index.html")) "The operator UI is missing."
    Assert-True (Test-Path (Join-Path $appRoot "pc\static\admin.html")) "The admin UI is missing."
    Assert-True (-not (Test-Path (Join-Path $appRoot "pc\tests"))) "The ZIP must not contain tests."
    Assert-True (-not (Test-Path (Join-Path $appRoot "pc\venv"))) "The ZIP must not contain a venv."
    Assert-True (-not (Test-Path (Join-Path $appRoot "pc\admin.config.json"))) "The ZIP contains local admin credentials."
    Assert-True (-not (Test-Path (Join-Path $appRoot "pc\admin_actions.log"))) "The ZIP contains a local audit log."
    $runtimeTests = Get-ChildItem (Join-Path $appRoot "runtime\Lib\site-packages") -Directory -Recurse |
        Where-Object { $_.Name -in @("test", "tests", "testing", "_tests") } |
        Select-Object -First 1
    Assert-True (-not $runtimeTests) "The ZIP contains third-party test modules."
    Assert-True (-not (Get-ChildItem $appRoot -Recurse -File -Include "*.db", "*.sqlite", "*.sqlite3" | Select-Object -First 1)) "The ZIP contains a database."
    Assert-True ((Get-ChildItem (Join-Path $appRoot "runtime") -Filter "*.dll" -File).Count -gt 0) "Native runtime DLLs are missing."
    $forbiddenPaths = @(
        "C:\Program Files\WorkBuddyAI\resources\vendor\python",
        (Join-Path $env:TEMP "Toughening-build-python-56b14118"),
        "C:\Dev\Toughening"
    )
    $textFiles = Get-ChildItem $appRoot -Recurse -File |
        Where-Object { $_.Extension -in @(".bat", ".cfg", ".ini", ".json", ".md", ".pth", ".py", ".txt") }
    foreach ($file in $textFiles) {
        $content = Get-Content $file.FullName -Raw
        foreach ($forbiddenPath in $forbiddenPaths) {
            Assert-True (-not ($content -and $content.Contains($forbiddenPath))) "A build-machine path was found in the ZIP: $($file.FullName)"
        }
    }

    $version = & $runtime --version
    if ($LASTEXITCODE -ne 0 -or $version.Trim() -ne "Python 3.13.14") {
        throw "Unexpected bundled interpreter version: $version"
    }
    & $runtime -c "import struct; assert struct.calcsize('P') == 8"
    if ($LASTEXITCODE -ne 0) { throw "The bundled interpreter is not 64-bit." }
    & $runtime -c "import sys; assert len(sys.path) == 4, sys.path; import annotated_types, anyio, click, colorama, fastapi, h11, httptools, idna, pydantic, pydantic_core._pydantic_core, dotenv, yaml, starlette, typing_extensions, typing_inspection, uvicorn, watchfiles, websockets; import pc.admin, pc.backup, pc.config, pc.db, pc.history, pc.reports, pc.storage, pc.server"
    if ($LASTEXITCODE -ne 0) { throw "An application or runtime dependency import failed." }

    $env:TOUGHENING_DATA_DIR = $dataRoot
    $env:TOUGHENING_ADMIN_DEFAULT_PASS = $password
    $env:TOUGHENING_PORT = [string]$testPort
    $legacyDir = Join-Path $appRoot "pc"
    $seedScript = Join-Path $testRoot "seed_legacy.py"
    @'
import json
from pathlib import Path
from pc import admin, db

legacy = Path(__file__).parent / "Toughening-PC-Windows" / "pc"
connection = db.open_db(str(legacy / "toughening.db"))
db.init_db(connection)
db.commit_record(connection, {
    "record_id": "portable-migration-record",
    "type": "cycle_summary",
    "payload": {"source": "legacy"},
})
db.close_db(connection)

salt, password_hash = admin.make_password_hash("PortableSmokeSecret")
(legacy / "admin.config.json").write_text(json.dumps({
    "username": "admin",
    "username_hash": admin.password_hash_to_base64(salt, password_hash),
    "created": "portable-smoke",
}), encoding="utf-8")
(legacy / "admin_actions.log").write_text("legacy audit entry\n", encoding="utf-8")
(legacy / "config.json").write_text(json.dumps({
    "db_path": "pc/toughening.db",
}), encoding="utf-8")
'@ | Set-Content -Path $seedScript -Encoding UTF8
    & $runtime $seedScript
    if ($LASTEXITCODE -ne 0) { throw "Could not create the legacy-data migration fixture." }

    Start-PortableServer
    $rootPage = Invoke-WebRequest -UseBasicParsing -Uri "$baseUrl/"
    Assert-True ($rootPage.StatusCode -eq 200) "Operator page did not return HTTP 200."

    $adminPage = Invoke-WebRequest -UseBasicParsing `
        -Uri "$baseUrl/admin" `
        -Headers @{ Authorization = "Basic " + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("$login`:$password")) }
    Assert-True ($adminPage.StatusCode -eq 200) "Authenticated admin page did not return HTTP 200."

    $socket = [System.Net.WebSockets.ClientWebSocket]::new()
    $cancel = [Threading.CancellationToken]::None
    $null = $socket.ConnectAsync([Uri]$webSocketUrl, $cancel).GetAwaiter().GetResult()
    Assert-True ($socket.State -eq [System.Net.WebSockets.WebSocketState]::Open) "GUI WebSocket did not connect."
    $null = $socket.CloseAsync([System.Net.WebSockets.WebSocketCloseStatus]::NormalClosure, "smoke test", $cancel).GetAwaiter().GetResult()
    $socket.Dispose()

    $headers = @{
        Authorization = "Basic " + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("$login`:$password"))
    }
    $dbInfo = Invoke-RestMethod -Uri "$baseUrl/api/admin/db" -Headers $headers
    Assert-True ($dbInfo.db_path -eq (Join-Path $dataRoot "toughening.db")) "The app did not use the stable user-data database path."
    $backup = Invoke-RestMethod -Method Post -Uri "$baseUrl/api/admin/backup" -Headers $headers
    Assert-True ($backup.path -and (Test-Path $backup.path)) "The admin backup endpoint failed."

    $verifyScript = Join-Path $testRoot "verify_data.py"
    @'
import os
import json
import sqlite3
from pathlib import Path

root = Path(os.environ["TOUGHENING_DATA_DIR"])
db_path = root / "toughening.db"
with sqlite3.connect(db_path) as connection:
    row = connection.execute(
        "SELECT record_id, payload_json FROM records WHERE record_id = ?",
        ("portable-migration-record",),
    ).fetchone()
    assert row and row[0] == "portable-migration-record", row
    assert '"source": "legacy"' in row[1], row
assert (root / "admin.config.json").is_file()
assert "legacy audit entry" in (root / "admin_actions.log").read_text(encoding="utf-8")
config = json.loads((root / "config.json").read_text(encoding="utf-8"))
assert config["db_path"] == str(db_path), config
legacy = Path(__file__).parent / "Toughening-PC-Windows" / "pc"
assert (legacy / "toughening.db").is_file()
assert (legacy / "admin.config.json").is_file()
assert (legacy / "admin_actions.log").is_file()
backups = list((root / "backups").glob("backup_*.sqlite"))
assert backups, "No backup file was created."
with sqlite3.connect(backups[-1]) as connection:
    assert connection.execute(
        "SELECT 1 FROM records WHERE record_id = ?",
        ("portable-migration-record",),
    ).fetchone()
'@ | Set-Content -Path $verifyScript -Encoding UTF8
    & $runtime $verifyScript
    if ($LASTEXITCODE -ne 0) { throw "Migration, database persistence, config, or backup verification failed." }

    Stop-PortableServer
    Start-PortableServer
    $secondHealth = Invoke-RestMethod -Uri "$baseUrl/health" -TimeoutSec 5
    Assert-True ($secondHealth.status -eq "ok") "Server did not restart successfully."
    & $runtime $verifyScript
    if ($LASTEXITCODE -ne 0) { throw "Persisted data did not survive a server restart." }

    Write-Host "Portable Windows smoke test passed: extracted path with spaces, x64 runtime, imports, HTTP, admin auth, WebSocket, data migration/persistence, restart, and SQLite backup."
}
finally {
    Stop-PortableServer
    if ($null -ne $oldDataDir) { $env:TOUGHENING_DATA_DIR = $oldDataDir } else { Remove-Item Env:TOUGHENING_DATA_DIR -ErrorAction SilentlyContinue }
    if ($null -ne $oldAdminPassword) { $env:TOUGHENING_ADMIN_DEFAULT_PASS = $oldAdminPassword } else { Remove-Item Env:TOUGHENING_ADMIN_DEFAULT_PASS -ErrorAction SilentlyContinue }
    if ($null -ne $oldPort) { $env:TOUGHENING_PORT = $oldPort } else { Remove-Item Env:TOUGHENING_PORT -ErrorAction SilentlyContinue }
    if (Test-Path $testRoot) { Remove-Item $testRoot -Recurse -Force }
}
