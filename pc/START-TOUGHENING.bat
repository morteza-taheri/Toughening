@echo off
setlocal
cd /d "%~dp0"
if not exist "runtime\python.exe" (
  echo ERROR: The bundled Python runtime is missing.
  echo Extract the complete Toughening-PC-Windows package before starting it.
  pause
  exit /b 1
)
echo Starting Toughening PC server...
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
