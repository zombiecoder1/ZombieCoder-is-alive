@echo off
REM ZombieCoder System - Windows Stop Script

echo 🛑 Stopping ZombieCoder services...
echo.

REM Kill Python processes by window title
taskkill /FI "WINDOWTITLE eq ZombieCoder Gateway*" /F >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo ✅ Gateway stopped
) else (
    echo ⚠️ Gateway was not running
)

taskkill /FI "WINDOWTITLE eq ZombieCoder Dashboard*" /F >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo ✅ Dashboard stopped
) else (
    echo ⚠️ Dashboard was not running
)

taskkill /FI "WINDOWTITLE eq Bengali NLP Agent*" /F >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo ✅ Bengali NLP Agent stopped
) else (
    echo ⚠️ Bengali NLP Agent was not running
)

echo.
echo ✅ All services stopped!
echo.

pause

