#!/bin/bash
# BizShoppy AI Backend - Startup script for macOS/Linux

echo "🚀 BizShoppy AI Backend Startup"
echo "================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+"
    exit 1
fi

echo "✓ Python found: $(python3 --version)"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo "📝 Creating .env from .env.example..."
    cp .env.example .env
    echo "❌ Please edit .env and add your GROQ_API_KEY"
    echo "   Then run this script again"
    exit 1
fi

# Check if dependencies are installed
echo "📚 Installing dependencies..."
pip install -q -r requirements.txt

# Run the app
echo ""
echo "✅ Starting BizShoppy AI Backend..."
echo "🌐 Server running at http://0.0.0.0:5000"
echo "📊 API health check: http://localhost:5000/api/chatbot/health"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python app.py
