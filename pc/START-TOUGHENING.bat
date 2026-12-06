@echo off
setlocal
cd /d "%~dp0"
if not defined LOCALAPPDATA (
  echo ERROR: Windows did not provide a LOCALAPPDATA directory for this user.
  pause
  exit /b 1
)
if not defined TOUGHENING_DATA_DIR set "TOUGHENING_DATA_DIR=%LOCALAPPDATA%\Toughening"
if not exist "runtime\python.exe" (
  echo ERROR: The bundled Python runtime is missing.
  echo Extract the complete Toughening-PC-Windows package before starting it.
  pause
  exit /b 1
)
if not exist "pc\server.py" (
  echo ERROR: The Toughening PC application files are missing.
  echo Extract the complete Toughening-PC-Windows package before starting it.
  pause
  exit /b 1
)
echo Starting Toughening PC server...
echo User data: %TOUGHENING_DATA_DIR%
echo Keep this window open while the application is in use.
echo Operator interface: http://127.0.0.1:8000/
echo Admin interface:    http://127.0.0.1:8000/admin
echo.
"runtime\python.exe" -m pc.server
set "RESULT=%ERRORLEVEL%"
echo.
echo Toughening server stopped with exit code %RESULT%.
pause
exit /b %RESULT%
