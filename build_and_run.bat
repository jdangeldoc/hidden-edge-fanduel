@echo off
setlocal enabledelayedexpansion
REM =====================================
REM NFL DFS: Build players_today.csv and run lineups
REM This script must be placed in the repo root:
REM   C:\Users\jdang\Documents\GitHub\hidden-edge-fanduel
REM =====================================

cd /d "%~dp0"

echo.
echo ===============================
echo  NFL DFS Builder and Runner
echo ===============================
echo  Working folder: %cd%
echo.

REM ---- Locate Python ----
where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [INFO] 'python' not found on PATH. Trying 'py -3'...
    set "PY=py -3"
) else (
    set "PY=python"
)

REM ---- Ask for projections CSV ----
set "PROJ="
set /p PROJ="Enter FULL path to your projections CSV (e.g. C:\Users\jdang\Downloads\projections_week1.csv): "
if "%PROJ%"=="" (
    echo [ERROR] You must provide a projections CSV path.
    pause
    exit /b 1
)
if not exist "%PROJ%" (
    echo [ERROR] File not found: "%PROJ%"
    echo         Place your projections CSV somewhere and rerun.
    pause
    exit /b 1
)

REM ---- Ask for week number ----
set "WEEK="
set /p WEEK="Enter NFL week number (1-18) [default 1]: "
if "%WEEK%"=="" set "WEEK=1"

REM ---- Ask injury source ----
set "INJ="
set /p INJ="Use Sleeper injuries? (Y/N) [Y]: "
if /I "%INJ%"=="" set "INJ=Y"
if /I "%INJ%"=="Y" (
    set "INJ_SRC=sleeper"
) else (
    set "INJ_SRC=none"
)

echo.
echo === Step 1: Build players_today.csv ===
"%PY%" hidden_edge_builder.py --projections "%PROJ%" --injuries %INJ_SRC% --week %WEEK% --out players_today.csv
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Builder failed. Check the projections CSV format and try again.
    pause
    exit /b 1
)

echo.
echo === Step 2: Run lineups ===
"%PY%" run_lineups.py --players players_today.csv
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Lineup run failed.
    pause
    exit /b 1
)

echo.
echo === Done. Results generated. ===
pause
