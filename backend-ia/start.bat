@echo off
REM BizShoppy AI Backend - Startup script for Windows

echo 🚀 BizShoppy AI Backend Startup
echo ================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 3 is not installed. Please install Python 3.11+
    exit /b 1
)

echo ✓ Python found: 
python --version

REM Check if venv exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate venv
echo 🔄 Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if .env exists
if not exist ".env" (
    echo ⚠️  .env file not found!
    echo 📝 Creating .env from .env.example...
    copy .env.example .env
    echo ❌ Please edit .env and add your GROQ_API_KEY
    echo    Then run this script again
    exit /b 1
)

REM Check if dependencies are installed
echo 📚 Installing dependencies...
pip install -q -r requirements.txt

REM Run the app
echo.
echo ✅ Starting BizShoppy AI Backend...
echo 🌐 Server running at http://0.0.0.0:5000
echo 📊 API health check: http://localhost:5000/api/chatbot/health
echo.
echo Press Ctrl+C to stop
echo.

python app.py

pause
