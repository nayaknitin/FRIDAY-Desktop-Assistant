
@echo off
title F.R.I.D.A.Y. Installer
color 0B

cd /d "%~dp0"

echo ========================================
echo       F.R.I.D.A.Y. WINDOWS SETUP
echo ========================================

py -3.11 --version >nul 2>&1

if errorlevel 1 (
    echo Python 3.11 is required.
    echo Download it from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Creating virtual environment...
py -3.11 -m venv .venv

if errorlevel 1 goto failed

echo Updating pip...
".venv\Scripts\python.exe" -m pip install --upgrade pip

if errorlevel 1 goto failed

echo Installing required libraries...
".venv\Scripts\python.exe" -m pip install -r requirements.txt

if errorlevel 1 goto failed

echo ========================================
echo Installation completed successfully!
echo ========================================

pause
exit /b 0

:failed
echo Installation failed. Check the errors above.
pause
exit /b 1
