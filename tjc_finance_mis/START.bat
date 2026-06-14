@echo off
REM =========================================================
REM TJC FINANCE MIS PLATFORM - STARTUP SCRIPT
REM =========================================================

echo.
echo ╔═══════════════════════════════════════════════════════╗
echo ║     TJC FINANCE MIS PLATFORM - Phase 1                ║
echo ║     Professional Financial Management System          ║
echo ╚═══════════════════════════════════════════════════════╝
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Python is not installed or not in PATH
    echo   Please install Python from https://www.python.org
    pause
    exit /b 1
)

echo ✓ Python found
echo.

REM Check if requirements are installed
echo ⏳ Checking dependencies...
pip show streamlit >nul 2>&1
if errorlevel 1 (
    echo ⏳ Installing required packages...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ✗ Failed to install requirements
        pause
        exit /b 1
    )
)

echo ✓ All dependencies installed
echo.

REM Initialize database
echo ⏳ Initializing database...
python database.py
echo ✓ Database ready
echo.

REM Start Streamlit app
echo ⏳ Starting TJC Finance MIS Platform...
echo.
echo ═══════════════════════════════════════════════════════
echo   🌐 Opening web dashboard...
echo   📍 Local URL: http://localhost:8501
echo ═══════════════════════════════════════════════════════
echo.

streamlit run app.py

pause
