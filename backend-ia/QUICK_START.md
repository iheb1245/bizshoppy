# BizShoppy IA Backend - Quick Start

## Quick Setup (2 minutes)

### 1. Get Groq API Key
- Go to https://console.groq.com
- Sign up (free)
- Create API key

### 2. Setup Project
```bash
cd backend-ia
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### 3. Configure
```bash
cp .env.example .env
# Edit .env and paste your Groq API key
```

### 4. Run
```bash
python app.py
```

Visit: `http://localhost:5000/api/chatbot/health`

## 4 Main Intents

| Intent | Example | Response |
|--------|---------|----------|
| **FAQ** | "Quelle est la politique de retour?" | Answer from knowledge base |
| **Product Search** | "Je cherche des baskets" | `search_query` for MySQL |
| **Order Tracking** | "Où est ma commande?" | `order_id` extracted |
| **Escalation** | "This is UNACCEPTABLE!!!" | Escalate to human |

## API Response Format

```json
{
  "response": "Friendly message in French",
  "intent": "faq|product_search|order_tracking|escalation",
  "data": {
    "search_query": "keywords or null",
    "order_id": "ID or null",
    "escalation": true/false
  },
  "session_id": "unique-id"
}
```

## Endpoints

- `POST /api/chatbot/message` - Send message
- `GET /api/chatbot/health` - Status check
- `GET /api/chatbot/session/<id>` - Get history
- `DELETE /api/chatbot/session/<id>` - Delete session

## Environment Variables

```env
GROQ_API_KEY=your_key_here
FLASK_ENV=development
PORT=5000
FRONTEND_URL=http://localhost:3000
```

## Test It

```bash
# FAQ test
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{"message": "Quelle est votre politique de retour?"}'

# Product search test
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{"message": "Je cherche un sac imperméable"}'
```

## Key Features

✅ Powered by Groq (llama-3.3-70b-versatile)  
✅ French primary + multilingual support  
✅ 4 core intents (FAQ, Search, Tracking, Escalation)  
✅ Conversation memory (last 10 messages)  
✅ Automatic frustration detection  
✅ JSON API for reliable parsing  
✅ CORS enabled for frontend  
✅ Production-ready error handling

## File Structure

```
backend-ia/
├── app.py              # Flask app + routes
├── config.py           # Configuration
├── requirements.txt    # Dependencies
├── .env.example        # Config template
├── README.md           # Full docs
│
├── routes/
│   └── chatbot.py      # API endpoints
├── services/
│   ├── groq_service.py       # LLM integration
│   ├── intent_service.py     # Intent detection
│   └── escalation_service.py # Escalation logic
└── data/
    └── knowledge_base.json   # FAQ database
```

## Troubleshooting

**Q: "GROQ_API_KEY not set"**  
A: Create `.env` file from `.env.example` and add your API key

**Q: "ModuleNotFoundError: No module named 'groq'"**  
A: Run `pip install -r requirements.txt`

**Q: "Port already in use"**  
A: Change PORT in `.env` to 5001 or kill existing process

## Next Steps

1. ✅ Backend running on http://localhost:5000
2. 📱 Connect Next.js frontend to `/api/chatbot/message`
3. 🔌 Link product search to Node.js backend
4. 📦 Link order tracking to Node.js backend
5. 🚀 Deploy to production

See `README.md` for full documentation.
