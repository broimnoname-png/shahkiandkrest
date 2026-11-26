@echo off
cd /d "%~dp0"

echo ================================
echo  Chess and Checkers vs Bots
echo ================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Install Python from https://www.python.org/
    echo Check "Add Python to PATH" during install.
    echo.
    pause
    exit /b 1
)

echo Launching game...
echo.

python main_tk.py

if errorlevel 1 (
    echo.
    echo Game exited with error.
) else (
    echo.
    echo Game closed.
)
pause
