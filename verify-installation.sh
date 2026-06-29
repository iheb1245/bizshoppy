#!/bin/bash
# AI Chatbot Integration - Verification Script

echo "========================================"
echo "  BizShoppy AI Chatbot - Verification"
echo "========================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

errors=0
warnings=0
success=0

# Function to check file
check_file() {
    local file=$1
    local name=$2
    
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓${NC} $name"
        ((success++))
    else
        echo -e "${RED}✗${NC} $name (NOT FOUND: $file)"
        ((errors++))
    fi
}

# Function to check directory
check_dir() {
    local dir=$1
    local name=$2
    
    if [ -d "$dir" ]; then
        echo -e "${GREEN}✓${NC} $name"
        ((success++))
    else
        echo -e "${RED}✗${NC} $name (NOT FOUND: $dir)"
        ((errors++))
    fi
}

echo -e "${YELLOW}Backend IA Files:${NC}"
check_dir "backend-ia" "backend-ia directory"
check_file "backend-ia/app.py" "app.py"
check_file "backend-ia/config.py" "config.py"
check_file "backend-ia/requirements.txt" "requirements.txt"
check_file "backend-ia/.env.example" ".env.example"
check_file "backend-ia/routes/chatbot.py" "routes/chatbot.py"
check_file "backend-ia/services/groq_service.py" "services/groq_service.py"
check_file "backend-ia/services/intent_service.py" "services/intent_service.py"
check_file "backend-ia/services/escalation_service.py" "services/escalation_service.py"
check_file "backend-ia/data/knowledge_base.json" "data/knowledge_base.json"
check_file "backend-ia/test_intents.py" "test_intents.py"
check_file "backend-ia/README.md" "README.md"
check_file "backend-ia/QUICK_START.md" "QUICK_START.md"

echo ""
echo -e "${YELLOW}Frontend Files:${NC}"
check_file "-Frontend-BizShoppy/src/hooks/useAIChatbot.ts" "useAIChatbot.ts"
check_file "-Frontend-BizShoppy/src/components/ui/AIChatbotButton.tsx" "AIChatbotButton.tsx"
check_file "-Frontend-BizShoppy/src/components/FloatingComponents.tsx" "FloatingComponents.tsx"
check_file "-Frontend-BizShoppy/.env.local.example" ".env.local.example"

echo ""
echo -e "${YELLOW}Backend Node.js Files:${NC}"
check_file "-Backend-BizShoppy/routes/aiIntegration.js" "aiIntegration.js"
check_file "-Backend-BizShoppy/.env.ai.example" ".env.ai.example"

echo ""
echo -e "${YELLOW}Documentation Files:${NC}"
check_file "AI_INTEGRATION_GUIDE.md" "AI_INTEGRATION_GUIDE.md"
check_file "INTEGRATION_COMPLETE.md" "INTEGRATION_COMPLETE.md"
check_file "QUICK_REFERENCE.md" "QUICK_REFERENCE.md"
check_file "startup.sh" "startup.sh"

echo ""
echo -e "${YELLOW}Configuration Status:${NC}"

if [ -f "backend-ia/.env" ]; then
    if grep -q "GROQ_API_KEY" "backend-ia/.env"; then
        if grep -q "GROQ_API_KEY=" "backend-ia/.env" && ! grep -q "GROQ_API_KEY=$" "backend-ia/.env"; then
            echo -e "${GREEN}✓${NC} backend-ia/.env has GROQ_API_KEY"
            ((success++))
        else
            echo -e "${YELLOW}⚠${NC} backend-ia/.env needs GROQ_API_KEY value"
            ((warnings++))
        fi
    else
        echo -e "${YELLOW}⚠${NC} backend-ia/.env exists but no GROQ_API_KEY"
        ((warnings++))
    fi
else
    echo -e "${YELLOW}⚠${NC} backend-ia/.env not created (use .env.example)"
    ((warnings++))
fi

if [ -f "-Frontend-BizShoppy/.env.local" ]; then
    echo -e "${GREEN}✓${NC} -Frontend-BizShoppy/.env.local exists"
    ((success++))
else
    echo -e "${YELLOW}⚠${NC} -Frontend-BizShoppy/.env.local not created (use .env.local.example)"
    ((warnings++))
fi

echo ""
echo -e "${YELLOW}Python Environment:${NC}"

if command -v python3 &> /dev/null; then
    echo -e "${GREEN}✓${NC} Python3 found: $(python3 --version)"
    ((success++))
else
    echo -e "${RED}✗${NC} Python3 not found"
    ((errors++))
fi

if [ -d "backend-ia/venv" ]; then
    echo -e "${GREEN}✓${NC} Virtual environment exists"
    ((success++))
else
    echo -e "${YELLOW}⚠${NC} Virtual environment not created (run: python -m venv backend-ia/venv)"
    ((warnings++))
fi

echo ""
echo -e "${YELLOW}Node.js Environment:${NC}"

if command -v node &> /dev/null; then
    echo -e "${GREEN}✓${NC} Node.js found: $(node --version)"
    ((success++))
else
    echo -e "${RED}✗${NC} Node.js not found"
    ((errors++))
fi

if [ -d "-Frontend-BizShoppy/node_modules" ]; then
    echo -e "${GREEN}✓${NC} Frontend dependencies installed"
    ((success++))
else
    echo -e "${YELLOW}⚠${NC} Frontend dependencies not installed (run: npm install)"
    ((warnings++))
fi

if [ -d "-Backend-BizShoppy/node_modules" ]; then
    echo -e "${GREEN}✓${NC} Backend dependencies installed"
    ((success++))
else
    echo -e "${YELLOW}⚠${NC} Backend dependencies not installed (run: npm install)"
    ((warnings++))
fi

echo ""
echo "========================================"
echo -e "${GREEN}✓ Success: $success${NC}"
echo -e "${YELLOW}⚠ Warnings: $warnings${NC}"
echo -e "${RED}✗ Errors: $errors${NC}"
echo "========================================"

if [ $errors -eq 0 ]; then
    echo -e "${GREEN}✓ All essential files present!${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Add GROQ_API_KEY to backend-ia/.env"
    echo "2. Run: cd backend-ia && pip install -r requirements.txt"
    echo "3. Start 3 services (see QUICK_REFERENCE.md)"
    exit 0
else
    echo -e "${RED}✗ Some files missing! See above.${NC}"
    exit 1
fi
