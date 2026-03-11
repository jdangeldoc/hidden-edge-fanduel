@echo off
REM ===== One-Click Fantasy Football Main Sunday Optimizer (Excludes Sunday Night) =====
REM Uses your existing Python install. No virtualenv required.
setlocal

REM Resolve to script directory (works even if launched from Desktop shortcut)
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

REM Ensure Python is available
where python >nul 2>&1
if errorlevel 1 (
  echo ERROR: Python not found on PATH. Install Python 3.10+ from https://www.python.org/downloads/ and re-run.
  pause
  exit /b 1
)

echo.
echo Installing/Updating required packages (pandas, requests, dateutil, pytz) if needed...
python -m pip install --upgrade pip >nul 2>&1
python -m pip install -r requirements.txt >nul 2>&1

echo.
echo Running optimizer...
python run_optimizer.py

echo.
echo Finished. Check the "output" folder for CSVs and the "history" folder for timestamped archives.
echo A log is saved to output\log.txt
pause
