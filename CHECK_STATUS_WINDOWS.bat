@echo off
REM ZombieCoder Service Status Checker for Windows

echo ╔═══════════════════════════════════════════════════════════════════╗
echo ║         🧠 ZombieCoder Service Status Checker                    ║
echo ╚═══════════════════════════════════════════════════════════════════╝
echo.

echo 📊 Checking services...
echo.

REM Check Gateway (8001)
echo [1/3] Gateway (Port 8001):
curl -s -o nul -w "       Status Code: %%{http_code}" http://127.0.0.1:8001/health
echo.
curl -s http://127.0.0.1:8001/health >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo        Status: ✅ RUNNING
) else (
    echo        Status: ❌ NOT RUNNING
)
echo.

REM Check Dashboard (8200)
echo [2/3] Dashboard (Port 8200):
curl -s -o nul -w "       Status Code: %%{http_code}" http://127.0.0.1:8200/
echo.
curl -s http://127.0.0.1:8200/ >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo        Status: ✅ RUNNING
) else (
    echo        Status: ❌ NOT RUNNING
)
echo.

REM Check Bengali NLP (8002)
echo [3/3] Bengali NLP (Port 8002):
curl -s -o nul -w "       Status Code: %%{http_code}" http://127.0.0.1:8002/health
echo.
curl -s http://127.0.0.1:8002/health >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo        Status: ✅ RUNNING
) else (
    echo        Status: ❌ NOT RUNNING
)
echo.

echo ═══════════════════════════════════════════════════════════════════
echo 📡 Quick Access Links:
echo ═══════════════════════════════════════════════════════════════════
echo.
echo    Dashboard:  http://127.0.0.1:8200/monitor
echo    Gateway:    http://127.0.0.1:8001/
echo    API Docs:   http://127.0.0.1:8001/docs
echo.

pause

