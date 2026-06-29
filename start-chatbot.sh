#!/bin/bash

# BizShoppy Chatbot - Startup Script for macOS/Linux
# Usage: ./start-chatbot.sh

echo ""
echo "============================================"
echo " BizShoppy AI Chatbot - Startup"
echo "============================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if required commands are available
check_command() {
    if ! command -v $1 &> /dev/null; then
        echo -e "${RED}✗ $1 is not installed${NC}"
        return 1
    fi
    echo -e "${GREEN}✓ $1 found${NC}"
    return 0
}

echo "Checking dependencies..."
check_command python3 || exit 1
check_command npm || exit 1
check_command redis-server
check_command mysql

echo ""
echo "Starting services..."
echo ""

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Shutting down services..."
    kill $REDIS_PID 2>/dev/null
    kill $FLASK_PID 2>/dev/null
    kill $NODE_PID 2>/dev/null
    kill $NEXT_PID 2>/dev/null
    exit 0
}

trap cleanup EXIT INT

# Start Redis (if available)
if command -v redis-server &> /dev/null; then
    echo "[1] Starting Redis server..."
    redis-server --port 6379 > /tmp/redis.log 2>&1 &
    REDIS_PID=$!
    sleep 1
    if redis-cli ping > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Redis started (PID: $REDIS_PID)${NC}"
    else
        echo -e "${RED}✗ Redis failed to start${NC}"
    fi
else
    echo -e "${YELLOW}⚠ Redis not found (caching disabled)${NC}"
fi

# Start Flask backend
echo "[2] Starting Flask backend..."
cd backend-ia
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠ .env file not found. Creating template...${NC}"
    python3 diagnose.py
fi

python3 -m flask run --port 5000 > /tmp/flask.log 2>&1 &
FLASK_PID=$!
echo -e "${GREEN}✓ Flask started (PID: $FLASK_PID)${NC}"
sleep 2

# Start Node backend
echo "[3] Starting Node.js backend..."
cd ../- Backend-BizShoppy
npm start > /tmp/node.log 2>&1 &
NODE_PID=$!
echo -e "${GREEN}✓ Node backend started (PID: $NODE_PID)${NC}"
sleep 2

# Start Next.js frontend
echo "[4] Starting Next.js frontend..."
cd ../-Frontend-BizShoppy
npm run dev > /tmp/nextjs.log 2>&1 &
NEXT_PID=$!
echo -e "${GREEN}✓ Next.js started (PID: $NEXT_PID)${NC}"
sleep 2

echo ""
echo "============================================"
echo -e " ${GREEN}Services started!${NC}"
echo "============================================"
echo ""
echo "Frontend: http://localhost:3000"
echo "Flask API: http://localhost:5000"
echo "Node API: http://localhost:4001"
echo ""
echo "Logs:"
echo "  Redis:  tail /tmp/redis.log"
echo "  Flask:  tail /tmp/flask.log"
echo "  Node:   tail /tmp/node.log"
echo "  Next:   tail /tmp/nextjs.log"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for all processes
wait
