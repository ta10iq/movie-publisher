@echo off
REM Movie Publisher - Desktop App Startup Script for Windows
REM This script starts the PyQt6 desktop application

echo.
echo ================================
echo   Movie Publisher - Desktop
echo   ناشر الأفلام - سطح المكتب
echo ================================
echo.

REM Activate virtual environment
if exist .venv\Scripts\activate.bat (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
) else (
    echo Creating virtual environment...
    python -m venv .venv
    call .venv\Scripts\activate.bat
)

REM Install requirements
echo Installing requirements...
pip install -r requirements.txt > nul 2>&1

REM Start the application
echo.
echo Starting application...
echo.

python main.py

pause
