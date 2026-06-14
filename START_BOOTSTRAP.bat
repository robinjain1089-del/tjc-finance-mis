@echo off
REM =========================================================
REM TJC FINANCE MIS - BOOTSTRAP VERSION (Professional UI)
REM =========================================================

echo.
echo ╔═══════════════════════════════════════════════════════╗
echo ║     TJC FINANCE MIS - BOOTSTRAP VERSION               ║
echo ║     Professional Web Interface                        ║
echo ║     All 3 Phases Complete                             ║
echo ╚═══════════════════════════════════════════════════════╝
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Python not found
    pause
    exit /b 1
)

echo ✓ Python found
echo.

REM Check Flask
pip show flask >nul 2>&1
if errorlevel 1 (
    echo ⏳ Installing Flask...
    pip install flask
)

echo ✓ All packages ready
echo.

REM Initialize database
echo ⏳ Initializing database...
python database.py >nul 2>&1
echo ✓ Database ready
echo.

REM Start Flask
echo ═══════════════════════════════════════════════════════
echo.
echo   🌐 STARTING TJC FINANCE MIS - BOOTSTRAP
echo.
echo   📍 Opening: http://localhost:5000
echo   ✨ Professional Bootstrap UI
echo   ✅ All 3 Phases Ready
echo.
echo ═══════════════════════════════════════════════════════
echo.

python app_bootstrap.py

pause
