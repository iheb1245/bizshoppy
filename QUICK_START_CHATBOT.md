# 🚀 Quick Start - BizShoppy AI Chatbot

## Start Services (Copy & Paste)

### Terminal 1: Redis
```bash
redis-server
```

### Terminal 2: Python Chatbot Backend
```bash
cd ~/Documents/GitHub/backend-ia
python -m flask run --port 5000
```

### Terminal 3: Node.js Backend
```bash
cd ~/Documents/GitHub/-Backend-BizShoppy
npm start
```

### Terminal 4: Next.js Frontend
```bash
cd ~/Documents/GitHub/-Frontend-BizShoppy
npm run dev
```

## Access Chatbot

Open browser: **http://localhost:3000**

Look for **orange button** in bottom-right corner → Click it!

## Example Interactions

### Product Search
```
You: "Je cherche un iPhone 15"
Bot: "Laissez-moi chercher les meilleurs iPhones 15! 🔍"
     [Shows real products from database]
```

### Order Tracking
```
You: "Où est ma commande #12345?"
Bot: "Votre commande #12345 est en livraison, arrivée demain! 🚚"
     [Real order status from database]
```

### Getting Help
```
You: "Le produit est cassé"
Bot: "Je suis désolé! On va arranger un remboursement immédiat. 👍"
     [Real solution, not just empathy]
```

### Feedback
- Click **👍** if response was helpful
- Click **👎** if response wasn't helpful
- System learns from your feedback

## Check Status

```bash
# Is chatbot healthy?
curl http://localhost:5000/api/chatbot/health

# View analytics
curl http://localhost:5000/api/chatbot/stats
```

## First-Time Setup

Only need to do ONCE:

```bash
# 1. Install dependencies
cd backend-ia && pip install -r requirements.txt
cd ../Frontend-BizShoppy && npm install

# 2. Create .env file in backend-ia/
# Copy the database credentials from your MySQL setup

# 3. Make sure MySQL is running with 'bizshoppy' database
# Make sure Redis is installed (comes with most OS now)
```

## File Locations

- **Chat Component**: `Frontend-BizShoppy/components/AIChatbotButton.tsx`
- **Backend API**: `backend-ia/routes/chatbot.py`
- **Database Queries**: `backend-ia/services/database_service.py`
- **Feedback System**: `backend-ia/services/feedback_service.py`
- **Cache Layer**: `backend-ia/services/cache_service.py`
- **AI Prompt**: `backend-ia/services/groq_service.py` (500+ lines)

## Common Commands

```bash
# Reset Redis cache
redis-cli FLUSHALL

# Check MySQL connection
mysql -u root -p bizshoppy
# SELECT COUNT(*) FROM products;

# View chatbot feedback
mysql -u root -p bizshoppy
# SELECT * FROM chatbot_feedback ORDER BY created_at DESC LIMIT 10;

# Stop all services
# Press Ctrl+C in each terminal

# Restart everything
# Close all terminals and start again from "Start Services" section
```

## Troubleshooting

**Chatbot button not showing?**
```bash
# Rebuild frontend
cd Frontend-BizShoppy
npm run build
npm run dev
```

**Getting API errors?**
```bash
# Check if backend is running
curl http://localhost:5000/api/chatbot/health

# Check if Redis is running
redis-cli ping
# Should respond: PONG
```

**Database connection error?**
```bash
# Verify MySQL is running with correct credentials
mysql -u root -p
# Type your password, should connect

# Check database exists
SHOW DATABASES;
# Should see 'bizshoppy'
```

## Performance

- First response: 2-4 seconds (calls Groq AI)
- Cached response: <200ms (instant!)
- Satisfaction rate target: >90%

## What's New (v1.0)

✨ Real-time product data
✨ User feedback system (👍/👎)
✨ Smart caching (Redis)
✨ Multilingual (FR/AR/Darija)
✨ Tunisian market context
✨ 7 specialized intent types
✨ Analytics dashboard

---

**Need help?** Check `CHATBOT_IMPLEMENTATION_GUIDE.md` for detailed documentation.

**All set?** Go to http://localhost:3000 and click the orange button! 🎉
