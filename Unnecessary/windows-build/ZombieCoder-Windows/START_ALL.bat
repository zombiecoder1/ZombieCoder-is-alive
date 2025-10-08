@echo off
title ZombieCoder Open-AI-Gateway Startup
color 0A

echo ========================================
echo  ZombieCoder Open-AI-Gateway
echo  "যেখানে কোড ও কথা বলে"
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.8+
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [INFO] Python found!
python --version

REM Check if venv exists
if not exist "venv" (
    echo.
    echo [INFO] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [SUCCESS] Virtual environment created!
)

REM Activate virtual environment
echo.
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo.
echo [INFO] Installing dependencies...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [WARNING] Some dependencies failed to install
)

REM Create logs directories
if not exist "logs" mkdir logs
if not exist "agents\bengali-nlp\logs" mkdir agents\bengali-nlp\logs
if not exist "agents\code-generation\logs" mkdir agents\code-generation\logs
if not exist "agents\code-review\logs" mkdir agents\code-review\logs
if not exist "agents\documentation\logs" mkdir agents\documentation\logs
if not exist "agents\testing\logs" mkdir agents\testing\logs
if not exist "agents\deployment\logs" mkdir agents\deployment\logs

echo.
echo ========================================
echo  Starting Services...
echo ========================================
echo.

REM Start Gateway
echo [1/7] Starting Gateway (Port 8001)...
start /B python zombie_openai_router.py > logs\gateway.log 2>&1
timeout /t 3 /nobreak >nul

REM Start Agents
echo [2/7] Starting Bengali NLP (Port 8002)...
cd agents\bengali-nlp
start /B python main.py > logs\bengali-nlp.log 2>&1
cd ..\..
timeout /t 2 /nobreak >nul

echo [3/7] Starting Code Generation (Port 8003)...
cd agents\code-generation
start /B python main.py > logs\code-generation.log 2>&1
cd ..\..
timeout /t 2 /nobreak >nul

echo [4/7] Starting Code Review (Port 8004)...
cd agents\code-review
start /B python main.py > logs\code-review.log 2>&1
cd ..\..
timeout /t 2 /nobreak >nul

echo [5/7] Starting Documentation (Port 8005)...
cd agents\documentation
start /B python main.py > logs\documentation.log 2>&1
cd ..\..
timeout /t 2 /nobreak >nul

echo [6/7] Starting Testing (Port 8006)...
cd agents\testing
start /B python main.py > logs\testing.log 2>&1
cd ..\..
timeout /t 2 /nobreak >nul

echo [7/7] Starting Deployment (Port 8007)...
cd agents\deployment
start /B python main.py > logs\deployment.log 2>&1
cd ..\..
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo  Checking Services...
echo ========================================
echo.

timeout /t 5 /nobreak >nul

REM Check if services are running
netstat -ano | findstr ":8001" >nul && (
    echo [OK] Gateway running on port 8001
) || (
    echo [ERROR] Gateway not running
)

netstat -ano | findstr ":8002" >nul && (
    echo [OK] Bengali NLP running on port 8002
) || (
    echo [ERROR] Bengali NLP not running
)

netstat -ano | findstr ":8003" >nul && (
    echo [OK] Code Generation running on port 8003
) || (
    echo [ERROR] Code Generation not running
)

netstat -ano | findstr ":8004" >nul && (
    echo [OK] Code Review running on port 8004
) || (
    echo [ERROR] Code Review not running
)

netstat -ano | findstr ":8005" >nul && (
    echo [OK] Documentation running on port 8005
) || (
    echo [ERROR] Documentation not running
)

netstat -ano | findstr ":8006" >nul && (
    echo [OK] Testing running on port 8006
) || (
    echo [ERROR] Testing not running
)

netstat -ano | findstr ":8007" >nul && (
    echo [OK] Deployment running on port 8007
) || (
    echo [ERROR] Deployment not running
)

echo.
echo ========================================
echo  All Services Started!
echo ========================================
echo.
echo  Gateway:           http://localhost:8001
echo  Bengali NLP:       http://localhost:8002
echo  Code Generation:   http://localhost:8003
echo  Code Review:       http://localhost:8004
echo  Documentation:     http://localhost:8005
echo  Testing:           http://localhost:8006
echo  Deployment:        http://localhost:8007
echo.
echo  To stop all services, run: STOP_ALL.bat
echo ========================================
echo.

pause

