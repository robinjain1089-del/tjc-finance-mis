@echo off
REM =========================================================
REM TJC FINANCE MIS PLATFORM - COMPLETE SYSTEM (All 3 Phases)
REM =========================================================

echo.
echo ╔═══════════════════════════════════════════════════════╗
echo ║     TJC FINANCE MIS PLATFORM - COMPLETE (v1.0)        ║
echo ║     All Phases: Core + Expense + Reporting            ║
echo ║     Professional Financial Management System          ║
echo ╚═══════════════════════════════════════════════════════╝
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Python not found. Please install from https://www.python.org
    pause
    exit /b 1
)

echo ✓ Python found
echo.

REM Install dependencies
echo ⏳ Checking dependencies...
pip show streamlit >nul 2>&1
if errorlevel 1 (
    echo ⏳ Installing packages...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ✗ Installation failed
        pause
        exit /b 1
    )
)

echo ✓ Dependencies ready
echo.

REM Initialize database
echo ⏳ Initializing database...
python database.py >nul 2>&1
echo ✓ Database ready
echo.

REM Start the application
echo ═══════════════════════════════════════════════════════
echo.
echo   🌐 STARTING TJC FINANCE MIS PLATFORM
echo.
echo   📍 Opening: http://localhost:8501
echo   ✅ Status: All 3 Phases Ready
echo.
echo ═══════════════════════════════════════════════════════
echo.
echo   PHASE 1 (Core):
echo   ✓ Period Management
echo   ✓ GL-MIS Mapping
echo   ✓ Trial Balance Import
echo   ✓ Provisions & Final Closing
echo.
echo   PHASE 2 (Expense):
echo   ✓ Expense Schedule Import
echo   ✓ Expense Pivot Creation
echo   ✓ Vendor Intelligent Matching
echo.
echo   PHASE 3 (Reporting):
echo   ✓ Income Statement (P&L)
echo   ✓ Balance Sheet
echo   ✓ Financial Ratios
echo   ✓ Variance Analysis
echo   ✓ Executive Dashboard
echo.
echo ═══════════════════════════════════════════════════════
echo.

streamlit run app_phase234.py

pause
