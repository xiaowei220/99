@echo off
title AI Animation Generator
cd /d "%~dp0"

echo.
echo   ============================================================
echo     AI Animation Generator v1.0
echo   ============================================================
echo.
echo   Starting...
echo.

REM Find Python
set PYTHON=
for %%p in (python python3 py) do (
    where %%p >nul 2>&1
    if not errorlevel 1 set PYTHON=%%p
)

if "%PYTHON%"=="" (
    for %%d in (
        "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
        "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    ) do (
        if exist %%d set PYTHON=%%d
    )
)

if "%PYTHON%"=="" (
    echo   [ERROR] Python not found! Please install Python 3.8+
    echo.
    pause
    exit /b 1
)

echo   Python: %PYTHON%
echo.

%PYTHON% main.py

echo.
echo   ============================================================
echo     Program exited
echo   ============================================================
pause
