# 🎯 Quick Reference - BizShoppy AI Chatbot

## 📍 File Locations & URIs

### Backend IA (Python/Flask)
| File | Purpose | Path |
|------|---------|------|
| **app.py** | Main Flask application | `backend-ia/app.py` |
| **config.py** | Environment config | `backend-ia/config.py` |
| **chatbot.py** | API routes | `backend-ia/routes/chatbot.py` |
| **groq_service.py** | LLM integration | `backend-ia/services/groq_service.py` |
| **intent_service.py** | Intent detection | `backend-ia/services/intent_service.py` |
| **escalation_service.py** | Escalation logic | `backend-ia/services/escalation_service.py` |
| **knowledge_base.json** | FAQ database | `backend-ia/data/knowledge_base.json` |
| **test_intents.py** | Test suite | `backend-ia/test_intents.py` |
| **requirements.txt** | Dependencies | `backend-ia/requirements.txt` |
| **.env.example** | Config template | `backend-ia/.env.example` |

### Frontend (Next.js/React)
| File | Purpose | Path |
|------|---------|------|
| **useAIChatbot.ts** | React hook | `-Frontend-BizShoppy/src/hooks/useAIChatbot.ts` |
| **AIChatbotButton.tsx** | UI component | `-Frontend-BizShoppy/src/components/ui/AIChatbotButton.tsx` |
| **FloatingComponents.tsx** | Widget wrapper | `-Frontend-BizShoppy/src/components/FloatingComponents.tsx` |
| **layout.tsx** | Integration point | `-Frontend-BizShoppy/app/layout.tsx` |
| **.env.local.example** | Config template | `-Frontend-BizShoppy/.env.local.example` |

### Backend Node.js (Express)
| File | Purpose | Path |
|------|---------|------|
| **aiIntegration.js** | AI routes | `-Backend-BizShoppy/routes/aiIntegration.js` |
| **index.js** | Route registration | `-Backend-BizShoppy/routes/index.js` |
| **.env.ai.example** | Config template | `-Backend-BizShoppy/.env.ai.example` |

### Documentation
| File | Purpose | Path |
|------|---------|------|
| **AI_INTEGRATION_GUIDE.md** | Complete guide | `AI_INTEGRATION_GUIDE.md` |
| **INTEGRATION_COMPLETE.md** | Summary | `INTEGRATION_COMPLETE.md` |
| **README.md** (Backend IA) | Backend docs | `backend-ia/README.md` |
| **QUICK_START.md** | Quick start | `backend-ia/QUICK_START.md` |
| **startup.sh** | Startup script | `startup.sh` |

---

## ⚡ Quick Commands

### Setup Backend
```bash
cd backend-ia
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add GROQ_API_KEY
```

### Launch Services
```bash
# Terminal 1
cd backend-ia && python app.py

# Terminal 2
cd -Backend-BizShoppy && npm run dev

# Terminal 3
cd -Frontend-BizShoppy && npm run dev
```

### Run Tests
```bash
cd backend-ia && python test_intents.py
```

### Access Points
| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:3000 | Web UI |
| AI Backend | http://localhost:5000 | LLM API |
| Node Backend | http://localhost:4001 | Products/Orders |
| Health Check | http://localhost:5000/health | Status |

---

## 🔑 Environment Variables

### backend-ia/.env
```env
GROQ_API_KEY=gsk_xxxxx  # REQUIRED
FLASK_ENV=development
PORT=5000
FRONTEND_URL=http://localhost:3000
BACKEND_NODE_URL=http://localhost:4001
```

### -Frontend-BizShoppy/.env.local
```env
NEXT_PUBLIC_API_URL=http://localhost:4001
NEXT_PUBLIC_AI_BACKEND_URL=http://localhost:5000
```

### -Backend-BizShoppy/.env (add these)
```env
AI_BACKEND_URL=http://localhost:5000
AI_BACKEND_ENABLED=true
```

---

## 🧪 Test Scenarios

### 1. FAQ Test
```bash
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{"message":"Politique de retour?","session_id":"test1"}'
```

### 2. Product Search Test
```bash
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{"message":"Je cherche des baskets","session_id":"test2"}'
```

### 3. Order Tracking Test
```bash
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{"message":"Où est ma commande #123?","session_id":"test3"}'
```

### 4. Escalation Test
```bash
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{"message":"C'\''EST IMPOSSIBLE!!!","session_id":"test4"}'
```

---

## 📊 4 Intents Overview

| Intent | Trigger | Response | Data |
|--------|---------|----------|------|
| **FAQ** | FAQ keywords in knowledge base | KB answer | None |
| **PRODUCT_SEARCH** | Search terms detected | "Searching..." | `search_query` |
| **ORDER_TRACKING** | Order ID found (#123) | "Fetching..." | `order_id` |
| **ESCALATION** | High frustration + caps/keywords | "Agent coming..." | `escalation: true` |

---

## 🔧 Troubleshooting Quick Fix

| Issue | Fix |
|-------|-----|
| ModuleNotFoundError | `pip install -r requirements.txt` |
| GROQ_API_KEY not set | Add to `.env` |
| Port already in use | Change PORT in `.env` |
| CORS error | Check `FRONTEND_URL` in `.env` |
| Connection refused | Start all 3 services |
| 404 on /api/chatbot | Check Flask routing |
| No chat button | Check `FloatingComponents.tsx` in layout |

---

## ✅ Production Checklist

- [ ] GROQ_API_KEY configured
- [ ] Requirements installed
- [ ] .env.local created
- [ ] AI routes registered
- [ ] Health checks pass
- [ ] Tests pass (7/7)
- [ ] Chat UI visible
- [ ] 4 intents work
- [ ] No console errors
- [ ] Ready to deploy

---

## 📞 Support Resources

| Resource | Link |
|----------|------|
| Full Integration Guide | [AI_INTEGRATION_GUIDE.md](AI_INTEGRATION_GUIDE.md) |
| Backend Documentation | [backend-ia/README.md](backend-ia/README.md) |
| Quick Start | [backend-ia/QUICK_START.md](backend-ia/QUICK_START.md) |
| Groq API Docs | https://console.groq.com/docs |
| Groq Console | https://console.groq.com |

---

## 🚀 One-Line Start (after setup)

```bash
# Terminal 1
cd backend-ia && python app.py

# Terminal 2
cd -Backend-BizShoppy && npm run dev

# Terminal 3
cd -Frontend-BizShoppy && npm run dev

# Terminal 4 (optional - tests)
cd backend-ia && python test_intents.py
```

Open: http://localhost:3000

---

**Status:** ✅ Ready for Production
**Last Updated:** 2024-05-26
