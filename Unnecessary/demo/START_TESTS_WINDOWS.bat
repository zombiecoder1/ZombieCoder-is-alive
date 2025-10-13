@echo off
REM ZombieCoder Automated Test Suite - Windows Launcher
REM Author: ZombieCoder Team
REM Date: October 13, 2025

echo ╔═══════════════════════════════════════════════════════════════════╗
echo ║       🧠 ZombieCoder System Integrity Test Suite                 ║
echo ║                 Windows Version                                   ║
echo ╚═══════════════════════════════════════════════════════════════════╝
echo.

REM Set paths
set PROJECT_ROOT=%cd%\..\..
set DEMO_DIR=%cd%
set LOG_DIR=%DEMO_DIR%\logs
set RESULT_DIR=%DEMO_DIR%\results
set SCRIPT_DIR=%DEMO_DIR%\scripts

REM Create directories
if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"
if not exist "%RESULT_DIR%" mkdir "%RESULT_DIR%"

echo 📊 Phase 1: Checking Service Status
echo ─────────────────────────────────────────────────────

REM Check Gateway
curl -s -o nul -w "Gateway (8001): %%{http_code}" http://127.0.0.1:8001/
echo.

REM Check Dashboard
curl -s -o nul -w "Dashboard (8200): %%{http_code}" http://127.0.0.1:8200/
echo.

REM Check Bengali NLP
curl -s -o nul -w "Bengali NLP (8002): %%{http_code}" http://127.0.0.1:8002/
echo.
echo.

echo 🧪 Phase 2: Running Smart Routing Tests
echo ─────────────────────────────────────────────────────

cd "%SCRIPT_DIR%"
python test_smart_routing.py > "%LOG_DIR%\smart_routing_test.log" 2>&1

if %ERRORLEVEL% EQU 0 (
    echo ✅ Smart Routing tests completed
) else (
    echo ❌ Smart Routing tests failed
)

echo.
echo 🌊 Phase 3: Running Streaming Performance Tests
echo ─────────────────────────────────────────────────────

python test_streaming_performance.py > "%LOG_DIR%\streaming_test.log" 2>&1

if %ERRORLEVEL% EQU 0 (
    echo ✅ Streaming performance tests completed
) else (
    echo ❌ Streaming performance tests failed
)

echo.
echo ═══════════════════════════════════════════════════════════════════
echo 📊 Test Summary
echo ═══════════════════════════════════════════════════════════════════
echo.
echo Results saved to: %RESULT_DIR%
echo Logs saved to: %LOG_DIR%
echo.
echo View results:
echo   - Summary: %RESULT_DIR%\test_summary.txt
echo   - Smart Routing: %RESULT_DIR%\system_full_report.json
echo   - Streaming: %RESULT_DIR%\stream_vs_nonstream_report.json
echo.
echo 🌐 View Dashboard: http://127.0.0.1:8200/monitor
echo.

pause

