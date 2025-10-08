@echo off
title ZombieCoder - System Status
color 0B

echo ========================================
echo  ZombieCoder System Status
echo ========================================
echo.

REM Check Gateway
curl -s http://localhost:8001/health >nul 2>&1
if %errorlevel%==0 (
    echo [OK] Gateway: http://localhost:8001 - HEALTHY
) else (
    echo [ERROR] Gateway: http://localhost:8001 - NOT RESPONDING
)

REM Check Bengali NLP
curl -s http://localhost:8002/health >nul 2>&1
if %errorlevel%==0 (
    echo [OK] Bengali NLP: http://localhost:8002 - HEALTHY
) else (
    echo [ERROR] Bengali NLP: http://localhost:8002 - NOT RESPONDING
)

REM Check Code Generation
curl -s http://localhost:8003/health >nul 2>&1
if %errorlevel%==0 (
    echo [OK] Code Generation: http://localhost:8003 - HEALTHY
) else (
    echo [ERROR] Code Generation: http://localhost:8003 - NOT RESPONDING
)

REM Check Code Review
curl -s http://localhost:8004/health >nul 2>&1
if %errorlevel%==0 (
    echo [OK] Code Review: http://localhost:8004 - HEALTHY
) else (
    echo [ERROR] Code Review: http://localhost:8004 - NOT RESPONDING
)

REM Check Documentation
curl -s http://localhost:8005/health >nul 2>&1
if %errorlevel%==0 (
    echo [OK] Documentation: http://localhost:8005 - HEALTHY
) else (
    echo [ERROR] Documentation: http://localhost:8005 - NOT RESPONDING
)

REM Check Testing
curl -s http://localhost:8006/health >nul 2>&1
if %errorlevel%==0 (
    echo [OK] Testing: http://localhost:8006 - HEALTHY
) else (
    echo [ERROR] Testing: http://localhost:8006 - NOT RESPONDING
)

REM Check Deployment
curl -s http://localhost:8007/health >nul 2>&1
if %errorlevel%==0 (
    echo [OK] Deployment: http://localhost:8007 - HEALTHY
) else (
    echo [ERROR] Deployment: http://localhost:8007 - NOT RESPONDING
)

echo.
echo ========================================
echo  Active Ports:
echo ========================================
netstat -ano | findstr ":800"

echo.
pause

