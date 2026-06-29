# Guide Complet d'Intégration - BizShoppy AI Chatbot

## Architecture

```
┌─────────────────────┐
│   Frontend (Next.js) │
│   Port 3000         │
└──────────┬──────────┘
           │
           │ HTTP POST /api/chatbot/message
           │
┌──────────▼──────────┐         ┌──────────────────┐
│  AI Backend (Flask) │─────────│  Groq LLM API    │
│  Port 5000          │         │  (Cloud)         │
└──────────┬──────────┘         └──────────────────┘
           │
           │ HTTP POST /api/ai/product-search
           │ HTTP POST /api/ai/order-tracking
           │
┌──────────▼──────────────┐
│ Backend Node.js (Express)
│ Port 4001
│ - Product Search
│ - Order Tracking
│ - MySQL Database
└─────────────────────────┘
```

## 1️⃣ Configuration Initiale

### 1.1 Backend IA (Python/Flask)

```bash
cd backend-ia

# Créer venv
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Installer dépendances
pip install -r requirements.txt

# Créer .env depuis template
cp .env.example .env

# Ajouter votre clé Groq API
# GROQ_API_KEY=gsk_xxxxxxxxxxxxx
```

**Fichier `.env` pour backend IA:**
```env
GROQ_API_KEY=votre_clé_groq_ici
FLASK_ENV=development
FLASK_DEBUG=True
HOST=0.0.0.0
PORT=5000
FRONTEND_URL=http://localhost:3000
BACKEND_NODE_URL=http://localhost:4001
```

### 1.2 Frontend (Next.js)

```bash
cd -Frontend-BizShoppy

# Créer fichier .env.local depuis template
cp .env.local.example .env.local

# Vérifier que NEXT_PUBLIC_AI_BACKEND_URL pointe vers Flask (port 5000)
# NEXT_PUBLIC_API_URL=http://localhost:4001  (Node.js backend)
# NEXT_PUBLIC_AI_BACKEND_URL=http://localhost:5000  (Flask AI backend)
```

**Fichier `.env.local` pour frontend:**
```env
NEXT_PUBLIC_API_URL=http://localhost:4001
NEXT_PUBLIC_AI_BACKEND_URL=http://localhost:5000
NEXT_PUBLIC_BASE_URL=http://localhost:3000
```

### 1.3 Backend Node.js

Pas de configuration spéciale requise. Les routes AI sont déjà intégrées dans `routes/aiIntegration.js`

## 2️⃣ Lancement des Services

### Dans Terminal 1 - Backend IA (Port 5000)
```bash
cd backend-ia
python app.py
```

Vous devriez voir:
```
✅ Starting BizShoppy AI Chatbot Backend
✅ Backend listening on port 5000
✅ Socket.io initialized and ready
```

### Dans Terminal 2 - Backend Node.js (Port 4001)
```bash
cd -Backend-BizShoppy
npm run dev
```

### Dans Terminal 3 - Frontend (Port 3000)
```bash
cd -Frontend-BizShoppy
npm run dev
```

## 3️⃣ Tester les 4 Intents

### Méthode 1: Test automatisé (Python)

```bash
cd backend-ia
python test_intents.py
```

Cela testera:
- ✅ Health Check
- ✅ FAQ Intent
- ✅ Product Search Intent
- ✅ Order Tracking Intent
- ✅ Escalation Intent
- ✅ Multilingual Support
- ✅ Conversation History

### Méthode 2: cURL (Manuel)

#### Test 1: Health Check
```bash
curl http://localhost:5000/api/chatbot/health
```

#### Test 2: FAQ
```bash
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Quelle est votre politique de retour?",
    "session_id": "test-1"
  }'
```

#### Test 3: Product Search
```bash
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Je cherche un sac imperméable pour vélo",
    "session_id": "test-2"
  }'
```

#### Test 4: Order Tracking
```bash
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Où est ma commande #123456?",
    "session_id": "test-3"
  }'
```

#### Test 5: Escalation
```bash
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "C'\''EST IMPOSSIBLE!!! Je veux parler à un HUMAIN!!!",
    "session_id": "test-4"
  }'
```

### Méthode 3: Frontend UI

1. Ouvrir `http://localhost:3000`
2. Cliquer sur le bouton Bizzy (violet, en bas à droite)
3. Tester les 4 intents:
   - FAQ: "Quelle est la politique de retour?"
   - Product Search: "Je cherche des baskets"
   - Order Tracking: "Où est ma commande?"
   - Escalation: "C'EST IMPOSSIBLE!!!"

## 4️⃣ Flux d'Intégration

### Frontend → AI Backend → Node.js Backend

```
User Message
    ↓
[Next.js Frontend]
    ↓
POST /api/chatbot/message
    ↓
[Flask AI Backend - Port 5000]
    ├─ Groq LLM API (Cloud)
    ├─ Intent Detection
    ├─ Extract Keywords/OrderID
    ↓
Response with Intent + Data
    ↓
[Next.js Frontend]
    ├─ Si intent = "product_search"
    │  └─ POST /api/ai/product-search
    │     ↓
    │     [Node.js Backend - Port 4001]
    │     └─ Query MySQL
    │
    ├─ Si intent = "order_tracking"
    │  └─ POST /api/ai/order-tracking
    │     ↓
    │     [Node.js Backend - Port 4001]
    │     └─ Query MySQL
    │
    └─ Si intent = "escalation"
       └─ Transfer to Human Agent
```

## 5️⃣ Structure des Réponses

### Request
```json
{
  "message": "Je cherche un sac imperméable",
  "session_id": "unique-id",
  "user_id": "user-123",
  "conversation_history": []
}
```

### Response
```json
{
  "response": "Vous cherchez un sac imperméable. Nous avons plusieurs options...",
  "intent": "product_search",
  "data": {
    "search_query": "sac imperméable",
    "order_id": null,
    "escalation": false
  },
  "session_id": "unique-id",
  "timestamp": "2024-05-26T10:30:00Z"
}
```

## 6️⃣ Intents Expliqués

### 1. FAQ (Foire Aux Questions)
- Réponse basée sur knowledge_base.json
- Intent: `"faq"`
- Exemple: "Quelle est la politique de retour?"

### 2. Product Search
- Extraction de mots-clés naturels
- Intent: `"product_search"`
- Data: `search_query` = mots-clés extraits
- Exemple: "Je cherche des baskets running"

### 3. Order Tracking
- Extraction ID commande
- Intent: `"order_tracking"`
- Data: `order_id` = numéro de commande
- Exemple: "Où est ma commande #123456?"

### 4. Escalation
- Détection frustration + mots clés
- Intent: `"escalation"`
- Data: `escalation: true`
- Exemple: "C'EST IMPOSSIBLE!!! Je veux parler à un HUMAIN!!!"

## 7️⃣ Troubleshooting

### ❌ Erreur: "GROQ_API_KEY not configured"
```bash
# Solution: Ajouter clé API dans backend-ia/.env
GROQ_API_KEY=votre_clé_ici
```

### ❌ Erreur CORS
```bash
# Vérifier dans .env du backend IA:
FRONTEND_URL=http://localhost:3000
```

### ❌ Port déjà utilisé
```bash
# Changer le PORT dans backend-ia/.env
PORT=5001  # ou autre port libre
```

### ❌ Connection refused
```bash
# Vérifier que les 3 services tournent:
# 1. Flask (5000): python app.py
# 2. Node.js (4001): npm run dev
# 3. Next.js (3000): npm run dev
```

## 8️⃣ Déploiement Production

### Backend IA (Flask)

**Sur serveur:**
```bash
# Production dependencies
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Ou avec systemd
sudo nano /etc/systemd/system/bizshoppy-ai.service
```

**Fichier systemd:**
```ini
[Unit]
Description=BizShoppy AI Backend
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/home/user/backend-ia
Environment="PATH=/home/user/backend-ia/venv/bin"
ExecStart=/home/user/backend-ia/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

### Frontend & Backend Node.js

**Avec Docker Compose:**
```yaml
version: '3.8'
services:
  ai-backend:
    build: ./backend-ia
    ports:
      - "5000:5000"
    environment:
      GROQ_API_KEY: ${GROQ_API_KEY}
      FLASK_ENV: production

  node-backend:
    build: ./-Backend-BizShoppy
    ports:
      - "4001:4001"
    environment:
      DATABASE_URL: ${DATABASE_URL}

  frontend:
    build: ./-Frontend-BizShoppy
    ports:
      - "3000:3000"
    environment:
      NEXT_PUBLIC_API_URL: http://localhost:4001
      NEXT_PUBLIC_AI_BACKEND_URL: http://localhost:5000
```

## 9️⃣ Checklist Final

- [ ] Backend IA créé et configuré
- [ ] .env avec GROQ_API_KEY ajouté
- [ ] Frontend .env.local créé
- [ ] Routes AI Integration ajoutées à Node.js
- [ ] 3 services tournent (Flask, Node.js, Next.js)
- [ ] Tests intents passent
- [ ] Chatbot visible en bas à droite du site
- [ ] 4 intents testés manuellement
- [ ] Responses JSON validées

## 🚀 Commandes Rapides

```bash
# Terminal 1 - AI Backend
cd backend-ia && python app.py

# Terminal 2 - Node Backend
cd -Backend-BizShoppy && npm run dev

# Terminal 3 - Frontend
cd -Frontend-BizShoppy && npm run dev

# Terminal 4 - Tests
cd backend-ia && python test_intents.py
```

## 📚 Documentation Supplémentaire

- [backend-ia/README.md](backend-ia/README.md) - Docs complètes backend IA
- [backend-ia/QUICK_START.md](backend-ia/QUICK_START.md) - Démarrage rapide
- Groq API: https://console.groq.com/docs

---

**Status:** ✅ Prêt pour production
**Last Updated:** 2024-05-26
