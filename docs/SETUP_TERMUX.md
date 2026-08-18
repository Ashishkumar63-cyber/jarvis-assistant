# Jarvis Setup Guide for Redmi Pad 2 (Termux)

## Prerequisites

✅ Termux installed on your Redmi Pad 2  
✅ GitHub account created (Ashishkumar63-cyber)  
✅ Internet connection  

---

## Step 1: Update Termux

Open **Termux** and run:

```bash
pkg update
pkg upgrade -y
```

---

## Step 2: Install Required Tools

```bash
pkg install git python nodejs -y
pkg install curl wget -y
```

---

## Step 3: Configure Git

```bash
git config --global user.name "Ashishkumar63-cyber"
git config --global user.email "your-email@gmail.com"
```

---

## Step 4: Clone the Repository

```bash
git clone https://github.com/Ashishkumar63-cyber/jarvis-assistant.git
cd jarvis-assistant
```

---

## Step 5: Set Up Backend (Python)

```bash
cd backend
pip install -r requirements.txt
```

---

## Step 6: Configure API Keys

You need to add your LLM API key. Choose ONE:

### **Option A: OpenAI API**
1. Go to https://platform.openai.com/api-keys
2. Create a new API key
3. Copy it
4. In Termux, create a file:
   ```bash
   nano .env
   ```
5. Add:
   ```
   OPENAI_API_KEY=your_key_here
   ```
6. Press Ctrl+X, then Y, then Enter

### **Option B: Groq API (Free & Fast)**
1. Go to https://console.groq.com
2. Sign up and create API key
3. Same steps as above

---

## Step 7: Run Backend Server

```bash
python main.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

## Step 8: Set Up Frontend (Flutter)

Open **new Termux session** (swipe from left):

```bash
cd ~/jarvis-assistant/flutter_app
flutter pub get
flutter run
```

---

## Step 9: Enable Device Features

On your Redmi Pad 2:

1. Go to **Settings → Apps → Permissions**
2. For the Jarvis app, enable:
   - ✅ Microphone
   - ✅ Camera
   - ✅ Storage

---

## Step 10: Set Up Password (Security)

When you first launch Jarvis:

1. You'll be prompted to create a **Master Password**
2. Enter a strong password (8+ characters)
3. Confirm it
4. **Save this password** - you'll need it to unlock device functions

---

## Testing Jarvis

1. **Say:** "Jarvis"
2. **Listen for:** "Yes, Sir. I am listening."
3. **Ask:** "What is the capital of France?"
4. **Wait for:** Jarvis responds with "Sir, the capital of France is..."

---

## Troubleshooting

### Backend won't start?
```bash
pip install -r requirements.txt  # Reinstall dependencies
python main.py
```

### Microphone not working?
1. Check Termux has microphone permission
2. In Termux: `termux-microphone-record`

### App crashes?
```bash
flutter clean
flutter pub get
flutter run
```

---

## Next Steps

- Add more LLM models
- Train on custom educational content
- Set up device automation (lock/unlock)
- Add notification system

**Need help?** Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
