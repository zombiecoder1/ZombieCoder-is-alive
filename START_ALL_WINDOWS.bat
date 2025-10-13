@echo off
REM ZombieCoder Complete System - Windows Launcher
REM Starts Gateway, Dashboard, and Bengali NLP Agent

echo ╔═══════════════════════════════════════════════════════════════════╗
echo ║         🧠 ZombieCoder System - Windows Edition                  ║
echo ╚═══════════════════════════════════════════════════════════════════╝
echo.

echo 🚀 Starting ZombieCoder services...
echo.

REM Start Gateway
echo [1/3] Starting Gateway on port 8001...
start "ZombieCoder Gateway" cmd /k "python zombie_openai_router.py"
timeout /t 3 /nobreak >nul

REM Start Dashboard
echo [2/3] Starting Dashboard on port 8200...
start "ZombieCoder Dashboard" cmd /k "python -m uvicorn server.monitor.rt_dashboard_pro:app --host 127.0.0.1 --port 8200"
timeout /t 3 /nobreak >nul

REM Start Bengali NLP Agent
echo [3/3] Starting Bengali NLP Agent on port 8002...
cd agents\bengali-nlp
start "Bengali NLP Agent" cmd /k "python main.py"
cd ..\..
timeout /t 2 /nobreak >nul

echo.
echo ✅ All services started!
echo.
echo ═══════════════════════════════════════════════════════════════════
echo 🌐 Access URLs:
echo ═══════════════════════════════════════════════════════════════════
echo.
echo   Dashboard:  http://127.0.0.1:8200/monitor
echo   Gateway:    http://127.0.0.1:8001/
echo   API Docs:   http://127.0.0.1:8001/docs
echo.
echo ═══════════════════════════════════════════════════════════════════
echo.
echo 📝 To run tests:
echo   cd Unnecessary\demo
echo   START_TESTS_WINDOWS.bat
echo.
echo 🛑 To stop all services:
echo   Run STOP_ALL_WINDOWS.bat
echo.

pause

