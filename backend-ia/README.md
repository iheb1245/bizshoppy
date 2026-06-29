# BizShoppy AI Chatbot Backend

API Flask complète pour un chatbot IA de support client pour la plateforme BizShoppy B2C marketplace.

## 🚀 Caractéristiques

- **Intelligence IA**: Powered by Groq with llama-3.3-70b-versatile model
- **Multilingual**: French primary with automatic language detection
- **4 Main Intents**: FAQ, Product Search, Order Tracking, Human Escalation
- **Real-time Sessions**: Conversation history management
- **CORS Enabled**: Works seamlessly with Next.js frontend & Node.js backend
- **Error Handling**: Comprehensive error handling and validation
- **JSON API**: Strict JSON response format for reliable parsing

## 📋 Prérequis

- Python 3.11+
- pip (Python package manager)
- Groq API Key (get from https://console.groq.com)

## 🔧 Installation

### 1. Clone the repository
```bash
cd backend-ia
```

### 2. Create virtual environment (recommended)
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup environment variables
```bash
# Copy example to .env
cp .env.example .env

# Edit .env and add your Groq API key
# GROQ_API_KEY=your_api_key_here
```

**To get a Groq API Key:**
1. Go to https://console.groq.com
2. Sign up or log in
3. Create a new API key
4. Copy it to your `.env` file

### 5. Run the server
```bash
python app.py
```

You should see:
```
✅ Starting BizShoppy AI Chatbot Backend
✅ Environment: development
✅ Debug mode: True
✅ CORS enabled for: http://localhost:3000
✅ Groq Model: llama-3.3-70b-versatile
✅ Running on http://0.0.0.0:5000
```

## 📚 API Endpoints

### 1. Send Message to Chatbot
**POST** `/api/chatbot/message`

**Request:**
```json
{
  "message": "Je cherche un sac imperméable pour vélo",
  "session_id": "unique-session-id",
  "user_id": "user-123",
  "conversation_history": [
    {
      "role": "user",
      "content": "Bonjour"
    },
    {
      "role": "assistant",
      "content": "Bonjour! Je suis Bizzy, votre assistant BizShoppy."
    }
  ]
}
```

**Response:**
```json
{
  "response": "Vous cherchez un sac imperméable pour le vélo. Nous avons plusieurs options disponibles. Puis-je affiner votre recherche? (couleur, marque, budget?)",
  "intent": "product_search",
  "data": {
    "search_query": "sac imperméable vélo",
    "order_id": null,
    "escalation": false
  },
  "session_id": "unique-session-id",
  "timestamp": "2024-05-26T10:30:00.000Z"
}
```

### 2. Health Check
**GET** `/api/chatbot/health`

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-05-26T10:30:00.000Z",
  "service": "BizShoppy AI Chatbot",
  "version": "1.0.0"
}
```

### 3. Get Session History
**GET** `/api/chatbot/session/{session_id}`

**Response:**
```json
{
  "session_id": "unique-session-id",
  "user_id": "user-123",
  "created_at": "2024-05-26T10:00:00.000Z",
  "messages": [...],
  "message_count": 5
}
```

### 4. Delete Session
**DELETE** `/api/chatbot/session/{session_id}`

**Response:**
```json
{
  "success": true,
  "message": "Session deleted",
  "session_id": "unique-session-id"
}
```

## 🧠 Intent Types

### 1. FAQ (Foire Aux Questions)
User asks about policies, shipping, returns, payments, account management.

**Example:** "Quelle est votre politique de retour?"

**Response contains:**
- Clear answer from knowledge base
- `intent: "faq"`

### 2. Product Search
User describes what they want in natural language.

**Example:** "Je cherche des baskets running taille 42"

**Response contains:**
- Natural language description of what they're looking for
- `intent: "product_search"`
- `data.search_query`: keywords for MySQL search

### 3. Order Tracking
User asks about their order status or delivery.

**Example:** "Où est ma commande #123456?"

**Response contains:**
- Acknowledgment and next steps
- `intent: "order_tracking"`
- `data.order_id`: extracted order number

### 4. Escalation
User is frustrated, angry, or request is too complex.

**Example:** "This is IMPOSSIBLE!!! I want to talk to a human NOW!!!"

**Response contains:**
- Polite message in French apologizing
- `intent: "escalation"`
- `data.escalation: true`
- Reference to human agent

## 🔐 Security Features

- ✅ CORS protection (only trusted origins)
- ✅ Input validation (max 2000 chars per message)
- ✅ API key never exposed in responses
- ✅ Security headers (X-Frame-Options, X-XSS-Protection, etc.)
- ✅ Error handling without exposing sensitive data
- ✅ Request logging for debugging

## 🔄 Integration with BizShoppy

### Frontend (Next.js) → AI Backend
```typescript
const response = await fetch('http://localhost:5000/api/chatbot/message', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    message: userInput,
    session_id: sessionId,
    user_id: currentUserId,
    conversation_history: previousMessages
  })
});
```

### AI Backend → Node.js Backend
When product search or order tracking is detected, send to Node.js:

```javascript
// For product search
await axios.post('http://localhost:4001/api/products', {
  search: response.data.search_query
});

// For order tracking
await axios.post('http://localhost:4001/api/orders/track', {
  order_id: response.data.order_id,
  user_id: userId
});
```

## 📁 Project Structure

```
backend-ia/
├── app.py                    # Flask application entry point
├── config.py                 # Configuration management
├── requirements.txt          # Python dependencies
├── .env.example             # Example environment variables
├── README.md                # This file
│
├── routes/
│   └── chatbot.py           # Chatbot API endpoints
│
├── services/
│   ├── groq_service.py      # Groq LLM integration
│   ├── intent_service.py    # Intent detection & refinement
│   └── escalation_service.py # Escalation logic
│
└── data/
    └── knowledge_base.json  # FAQ knowledge base
```

## 🛠️ Configuration

Edit `.env` to customize:

```env
# Flask
FLASK_ENV=development
FLASK_DEBUG=True

# Server
HOST=0.0.0.0
PORT=5000

# CORS
FRONTEND_URL=http://localhost:3000

# Groq
GROQ_API_KEY=your_api_key
GROQ_MODEL=llama-3.3-70b-versatile
MAX_TOKENS=1000
TEMPERATURE=0.7
```

## 📊 Knowledge Base

Edit `data/knowledge_base.json` to update FAQ content. Current topics:

- 🚚 Shipping policies
- 🔄 Returns (30 days)
- 💳 Payment (ClickToPay only)
- 👥 Vendor contact
- 📦 Order tracking
- 👤 Account creation
- 🏪 Seller registration
- 🔒 Account security
- 📋 Product listings

## 🐛 Troubleshooting

### ImportError: No module named 'groq'
```bash
pip install -r requirements.txt
```

### GROQ_API_KEY not set
```bash
# Create .env file from .env.example
cp .env.example .env
# Add your API key
```

### Port 5000 already in use
```bash
# Change PORT in .env
PORT=5001
```

### CORS errors
Make sure `FRONTEND_URL` in `.env` matches your frontend URL:
```env
FRONTEND_URL=http://localhost:3000
```

## 📝 Response Format

All responses follow this JSON structure:

```json
{
  "response": "string (user-facing message in French)",
  "intent": "faq|product_search|order_tracking|escalation|general",
  "data": {
    "search_query": "null or search keywords",
    "order_id": "null or order ID",
    "escalation": "boolean"
  },
  "session_id": "string",
  "timestamp": "ISO 8601 timestamp"
}
```

## 🧪 Testing with cURL

### Test health check
```bash
curl http://localhost:5000/api/chatbot/health
```

### Test FAQ
```bash
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Quelle est votre politique de retour?",
    "session_id": "test-session",
    "user_id": "user-123"
  }'
```

### Test product search
```bash
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Je cherche un sac imperméable pour vélo",
    "session_id": "test-session"
  }'
```

## 🔗 Related Documentation

- [Groq API Docs](https://console.groq.com/docs)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [BizShoppy Backend](../-Backend-BizShoppy/README.md)
- [BizShoppy Frontend](../-Frontend-BizShoppy/README.md)

## 📄 License

Part of BizShoppy Project

## 👤 Support

For issues or questions:
1. Check troubleshooting section above
2. Review `.env` configuration
3. Check Groq API key validity
4. Review logs for error messages

---

**Chatbot Persona:** Bizzy - Friendly, professional, bilingual assistant for BizShoppy marketplace
