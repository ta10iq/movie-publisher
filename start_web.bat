@echo off
REM Movie Publisher - Web Server Startup Script for Windows
REM This script starts the Flask web server on 192.168.0.101:5000

echo.
echo ================================
echo   Movie Publisher - Web Server
echo   ناشر الأفلام - خادم الويب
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

REM Start the server
echo.
echo Starting server...
echo.
echo ================================
echo   Server is running on:
echo   http://localhost:5000
echo   http://192.168.0.101:5000
echo ================================
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py

pause
