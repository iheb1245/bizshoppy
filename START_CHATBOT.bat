@echo off
REM BizShoppy Chatbot - Windows Startup Script
REM This script will start all required services in separate windows

echo.
echo ============================================
echo  BizShoppy AI Chatbot - Startup
echo ============================================
echo.

REM Check if Node is installed
where npm >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

REM Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python from https://python.org/
    pause
    exit /b 1
)

REM Check if Redis is available
where redis-cli >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Warning: Redis not found in PATH
    echo Redis caching will be disabled
    echo To enable: Install Redis from https://github.com/microsoftarchive/redis/releases
    echo.
)

echo.
echo Starting services...
echo.

REM Start Redis (if available)
where redis-server >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    echo [1] Starting Redis server...
    start "Redis Server" cmd /k "redis-server"
    timeout /t 2
) else (
    echo [1] Redis server not found (optional, caching disabled)
)

REM Start Flask backend
echo [2] Starting Flask backend...
start "Flask Backend" cmd /k "cd /d %~dp0backend-ia && python -m flask run --port 5000"
timeout /t 3

REM Start Node backend
echo [3] Starting Node.js backend...
start "Node Backend" cmd /k "cd /d %~dp0-Backend-BizShoppy && npm start"
timeout /t 3

REM Start Next.js frontend
echo [4] Starting Next.js frontend...
start "Next.js Frontend" cmd /k "cd /d %~dp0-Frontend-BizShoppy && npm run dev"
timeout /t 2

echo.
echo ============================================
echo  Services started!
echo ============================================
echo.
echo Frontend: http://localhost:3000
echo Flask API: http://localhost:5000
echo Node API: http://localhost:4001
echo.
echo Note: Allow services 5-10 seconds to fully start
echo Errors in any window? Check the console for details
echo.
pause
