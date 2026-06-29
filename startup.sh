#!/bin/bash
# BizShoppy AI Chatbot - Startup Script

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  BizShoppy AI Chatbot - Démarrage${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Check Python
echo -e "${YELLOW}[1/4]${NC} Vérification Python..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 non trouvé${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python trouvé: $(python3 --version)${NC}\n"

# Check Node.js
echo -e "${YELLOW}[2/4]${NC} Vérification Node.js..."
if ! command -v node &> /dev/null; then
    echo -e "${RED}✗ Node.js non trouvé${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Node.js trouvé: $(node --version)${NC}\n"

# Setup Python env
echo -e "${YELLOW}[3/4]${NC} Configuration Backend IA..."
cd backend-ia

if [ ! -d "venv" ]; then
    echo "Création virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate 2>/dev/null || . venv\Scripts\activate 2>/dev/null

if [ ! -f ".env" ]; then
    echo "Création .env depuis template..."
    cp .env.example .env
    echo -e "${YELLOW}⚠ IMPORTANT: Ajouter GROQ_API_KEY dans backend-ia/.env${NC}"
fi

pip install -q -r requirements.txt
echo -e "${GREEN}✓ Backend IA prêt${NC}\n"

# Check frontend setup
echo -e "${YELLOW}[4/4]${NC} Vérification Frontend..."
cd ../-Frontend-BizShoppy

if [ ! -f ".env.local" ]; then
    echo "Création .env.local depuis template..."
    cp .env.local.example .env.local
fi

echo -e "${GREEN}✓ Frontend prêt${NC}\n"

# Print startup instructions
echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}✓ Configuration Complète!${NC}"
echo -e "${BLUE}========================================${NC}\n"

echo -e "${YELLOW}Démarrer 3 Terminals Séparés:${NC}\n"

echo -e "${BLUE}Terminal 1 - Backend IA (Port 5000):${NC}"
echo "cd backend-ia && python app.py\n"

echo -e "${BLUE}Terminal 2 - Backend Node.js (Port 4001):${NC}"
echo "cd -Backend-BizShoppy && npm run dev\n"

echo -e "${BLUE}Terminal 3 - Frontend (Port 3000):${NC}"
echo "cd -Frontend-BizShoppy && npm run dev\n"

echo -e "${YELLOW}Ensuite (Terminal 4 - Tests):${NC}"
echo "cd backend-ia && python test_intents.py\n"

echo -e "${YELLOW}Ouvrir: ${NC}http://localhost:3000\n"

echo -e "${GREEN}Pour plus d'infos: AI_INTEGRATION_GUIDE.md${NC}\n"
