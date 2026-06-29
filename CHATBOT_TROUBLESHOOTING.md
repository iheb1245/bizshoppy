# 🔧 Chatbot Backend - Troubleshooting Guide

## Error: "Failed to fetch" from Frontend

This error means the **frontend cannot connect to the backend**. Here's how to fix it:

---

## Step 1: Verify Flask Server is Running

### Check if Flask is actually running:

```bash
# In a new terminal
curl http://localhost:5000/health
```

**Expected output:**
```json
{
  "status": "healthy",
  "service": "BizShoppy AI Chatbot Backend",
  "version": "1.0.0",
  ...
}
```

**If you get `Failed to connect`** → Flask is NOT running. Go to Step 2.

---

## Step 2: Start Flask Server Correctly

### Make sure you're in the right directory:

```bash
cd ~/Documents/GitHub/backend-ia
```

### Check if dependencies are installed:

```bash
pip list | grep flask
```

If Flask is not listed, install dependencies:

```bash
pip install -r requirements.txt
```

### Run the diagnostic script:

```bash
python diagnose.py
```

This will tell you exactly what's wrong.

### Start Flask:

```bash
python -m flask run --port 5000
```

**You should see:**
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

If you get an error, continue to the next section.

---

## Step 3: Common Startup Errors

### Error: "ModuleNotFoundError: No module named 'flask'"

**Solution:**
```bash
pip install flask flask-cors groq python-dotenv mysql-connector-python redis
```

### Error: "GROQ_API_KEY not set in environment variables"

**Solution:** Create `.env` file in `backend-ia/`:

```bash
# Copy the template
cp .env.example .env

# Edit it with your Groq API key
nano .env

# Or Windows:
notepad .env
```

**Required variables:**
```
GROQ_API_KEY=your_key_here
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=bizshoppy
```

### Error: "Cannot connect to MySQL"

**Solutions:**
1. Check MySQL is running:
   ```bash
   mysql -u root -p
   # Type your password and press Enter
   # If it works, you're connected
   ```

2. Verify database exists:
   ```bash
   SHOW DATABASES;
   ```
   Should show `bizshoppy` database.

3. If database doesn't exist, create it:
   ```bash
   CREATE DATABASE bizshoppy;
   ```

### Error: "Cannot connect to Redis"

**Solutions:**
1. Check Redis is running:
   ```bash
   redis-cli ping
   # Should respond: PONG
   ```

2. Start Redis:
   ```bash
   redis-server
   ```

3. If Redis is not installed:
   ```bash
   # Ubuntu/Debian
   sudo apt-get install redis-server
   
   # macOS
   brew install redis
   
   # Windows
   # Use WSL or install Windows version from:
   # https://github.com/microsoftarchive/redis/releases
   ```

---

## Step 4: Verify Backend is Working

Once Flask is running, test these endpoints:

```bash
# Health check
curl http://localhost:5000/health

# Root endpoint
curl http://localhost:5000/

# Test chatbot message
curl -X POST http://localhost:5000/api/chatbot/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Bonjour",
    "session_id": "test123"
  }'
```

If all these work, the backend is fine. The issue is likely **CORS** or **URL mismatch**.

---

## Step 5: Check Frontend Configuration

### Verify environment variable:

In `Frontend-BizShoppy`, check your `.env.local`:

```bash
# Should contain:
NEXT_PUBLIC_CHATBOT_URL=http://localhost:5000
```

If not set, add it:

```bash
echo "NEXT_PUBLIC_CHATBOT_URL=http://localhost:5000" >> .env.local
```

### Rebuild frontend:

```bash
cd Frontend-BizShoppy
npm run build
npm run dev
```

---

## Step 6: Check Browser Console

Open the browser console (F12) and look for:

1. **Network errors**: Check the "Network" tab
   - Look for failed requests to `http://localhost:5000`
   - Check the response

2. **Console errors**: Check the "Console" tab
   - Look for CORS errors
   - Look for "Failed to fetch" messages

3. **Application tab**: Check local storage
   - Look for cached configuration

---

## Step 7: CORS Issues

If you see CORS errors like:
```
Access to XMLHttpRequest at 'http://localhost:5000/...' 
from origin 'http://localhost:3000' 
has been blocked by CORS policy
```

**Solution:** CORS is already enabled in Flask (line 21 of `app.py`).

But verify it's there:

```python
# In backend-ia/app.py (line 21)
from flask_cors import CORS
CORS(app)  # This line enables CORS
```

If not there, add it.

---

## Step 8: Full Startup Sequence

If everything is failing, try the complete restart:

```bash
# Terminal 1: Redis
redis-server

# Terminal 2: Flask Backend (wait for "Running on...")
cd ~/Documents/GitHub/backend-ia
python diagnose.py    # Check everything first
python -m flask run --port 5000

# Terminal 3: Next.js Frontend (wait for "ready on...")
cd ~/Documents/GitHub/-Frontend-BizShoppy
npm run dev

# Terminal 4: Test
curl http://localhost:5000/health    # Should work
curl http://localhost:3000/          # Should work
```

---

## Quick Diagnostic Commands

```bash
# Check all services
echo "Flask:" && curl -s http://localhost:5000/health | head -1
echo "Frontend:" && curl -s http://localhost:3000/ | head -1
echo "Redis:" && redis-cli ping
echo "MySQL:" && mysql -u root -p -e "SELECT 1;" 2>/dev/null && echo "OK" || echo "FAIL"

# Check ports in use
# macOS/Linux:
lsof -i :5000
lsof -i :3000

# Windows PowerShell:
netstat -ano | findstr :5000
netstat -ano | findstr :3000
```

---

## Debug Mode

Enable detailed logging:

```python
# In backend-ia/app.py, add:
import logging
logging.basicConfig(level=logging.DEBUG)
```

Then restart Flask and watch for detailed error messages.

---

## Still Not Working?

1. Check the logs carefully - they usually tell you exactly what's wrong
2. Run `python diagnose.py` to get a full diagnostic report
3. Make sure **all 4 services are running** (Redis, MySQL, Flask, Next.js)
4. Try accessing http://localhost:5000 directly in your browser
5. Check firewall settings - port 5000 might be blocked

---

## Common Port Conflicts

If Flask won't start because port 5000 is in use:

```bash
# Find what's using port 5000
lsof -i :5000          # macOS/Linux
netstat -ano | findstr :5000  # Windows

# Kill the process
kill <PID>             # macOS/Linux
taskkill /PID <PID> /F # Windows

# Or use a different port
python -m flask run --port 5001
# Then update NEXT_PUBLIC_CHATBOT_URL=http://localhost:5001
```

---

## Get Help

If you're still stuck, collect this info:

1. Output of `python diagnose.py`
2. Error message from Flask terminal
3. Error message from browser console (F12)
4. Output of `netstat -ano | findstr :5000` (Windows) or `lsof -i :5000` (macOS/Linux)

Then check the implementation guide: `CHATBOT_IMPLEMENTATION_GUIDE.md`

---

**Last Resort**: Restart everything from scratch

```bash
# Kill all services
# Close all terminals

# Start fresh
redis-server                                    # Terminal 1
cd backend-ia && python -m flask run --port 5000  # Terminal 2
cd -Frontend-BizShoppy && npm run dev           # Terminal 3

# Visit http://localhost:3000
```

