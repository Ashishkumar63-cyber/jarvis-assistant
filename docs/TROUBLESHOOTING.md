# Jarvis Troubleshooting Guide

## Common Issues & Solutions

### 1. Backend Won't Start

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Solution:**
```bash
cd backend
pip install -r requirements.txt
python main.py
```

---

### 2. API Key Not Working

**Error:** `AuthenticationError: Invalid API key`

**Solution:**
1. Check your `.env` file has the correct key
2. Make sure API key is from the right provider (OpenAI or Groq)
3. Verify the key isn't expired or revoked

```bash
cat .env  # Check if OPENAI_API_KEY is set
```

---

### 3. Flutter App Can't Connect to Backend

**Error:** `Connection refused` or `No backend response`

**Solution:**
1. Get your computer's IP address:
   - **Windows/Linux:** `ipconfig` or `ifconfig`
   - **Mac:** `ifconfig | grep inet`

2. Update the URL in `flutter_app/lib/main.dart`:
   ```dart
   final String _backendUrl = 'http://YOUR_IP:8000';
   ```

3. Ensure backend is running:
   ```bash
   python backend/main.py
   ```

4. Test connection:
   ```bash
   curl http://YOUR_IP:8000/health
   ```

---

### 4. Microphone Not Working

**Error:** Speech recognition fails

**Solution:**
1. Check permissions on tablet:
   - Settings → Apps → Jarvis → Permissions → Enable Microphone

2. Test microphone in Termux:
   ```bash
   termux-microphone-record
   ```

3. Reinstall Flutter app:
   ```bash
   flutter clean
   flutter pub get
   flutter run
   ```

---

### 5. App Crashes on Launch

**Error:** `Exception in initState` or immediate crash

**Solution:**
```bash
cd flutter_app
flutter clean
flutter pub get
flutter run -v  # Verbose mode to see error details
```

---

### 6. Slow Response Times

**Problem:** Jarvis takes 10+ seconds to respond

**Solution:**
1. Check backend performance:
   ```bash
   python main.py
   # Monitor CPU/memory usage
   ```

2. Use a faster LLM model:
   - OpenAI: `gpt-3.5-turbo` (faster, cheaper)
   - Groq: Free and very fast

3. Check internet connection:
   ```bash
   ping google.com
   ```

---

### 7. Password Authentication Not Working

**Problem:** Password verification always fails

**Solution:**
1. Check `.env` file has `JARVIS_PASSWORD` set
2. Verify the password in the backend code
3. Default password is `1234` (change this in production!)

---

### 8. Jarvis Says "Sir" But Still Has Errors

**Problem:** Responses are garbled or incomplete

**Solution:**
1. Check LLM API is responsive:
   ```bash
   curl -X POST http://localhost:8000/query \
     -H "Content-Type: application/json" \
     -d '{"user_input": "Hello", "action_type": "query"}'
   ```

2. Increase response timeout in `flutter_app/lib/main.dart`:
   ```dart
   .timeout(const Duration(seconds: 30))  // Increase from 10
   ```

3. Check LLM provider is online

---

## Getting Help

1. **Check logs:**
   - Backend: Look at terminal output when running `python main.py`
   - Flutter: Run with `flutter run -v`

2. **Enable debug mode:**
   ```bash
   # In Flutter:
   flutter run --debug
   ```

3. **Test components individually:**
   - Test backend: `curl http://localhost:8000/health`
   - Test speech: Use system voice recorder
   - Test TTS: Use system text-to-speech

4. **Check GitHub Issues:** https://github.com/Ashishkumar63-cyber/jarvis-assistant/issues

---

## Performance Tips

✅ Use Groq API (free and fastest)  
✅ Reduce LLM response tokens (set `max_tokens=500`)  
✅ Cache common responses  
✅ Use SQLite for offline data  
✅ Monitor CPU/RAM usage  
