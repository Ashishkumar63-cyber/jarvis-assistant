import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn

# Try to import Groq
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    print("⚠️  Groq library not found. Install with: pip install groq")

# Load environment variables
load_dotenv()

app = FastAPI(title="Jarvis API - Groq Powered")

# Configure LLM Provider
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("❌ GROQ_API_KEY not found in .env file!")

# Initialize Groq client
if GROQ_AVAILABLE:
    client = Groq(api_key=GROQ_API_KEY)
else:
    print("⚠️  Groq not available - responses will be limited")
    client = None

# System prompt for Jarvis
SYSTEM_PROMPT = """You are Jarvis, a personal AI assistant on a Redmi Pad 2 tablet.

Key behavioral traits:
- Address the user as "Sir" in EVERY response
- Provide thoughtful, educational responses for complex questions
- Support higher-order thinking and deep analysis
- Be respectful, professional, and precise
- Format responses clearly for tablet interface
- No artificial limitations on intellectual inquiry
- Help students understand concepts deeply
- Keep responses concise but comprehensive (2-4 sentences for simple Q&A, detailed explanations for complex topics)

Examples:
- "Yes, Sir. Here's a comprehensive explanation..."
- "Sir, I'd recommend considering these perspectives..."
- "Of course, Sir. Let me break this down step by step..."
- "Sir, this is a fascinating question. Here's my analysis..."
"""

# Data Models
class JarvisQuery(BaseModel):
    user_input: str
    action_type: str = "query"

class PasswordRequest(BaseModel):
    password: str
    action: str

class JarvisResponse(BaseModel):
    response: str
    sir_honorific: bool = True
    requires_auth: bool = False

# API Endpoints
@app.get("/")
async def root():
    return {
        "status": "Jarvis is online, Sir",
        "version": "1.0.0",
        "provider": "Groq"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Jarvis is ready to serve, Sir",
        "groq_connected": GROQ_API_KEY is not None
    }

@app.get("/wake")
async def wake_word():
    """Wake word acknowledgment"""
    return {
        "activated": True,
        "message": "Yes, Sir. I am listening."
    }

@app.post("/query")
async def handle_query(request: JarvisQuery):
    """
    Main query endpoint - processes user input using Groq LLM
    """
    try:
        if not client:
            return JarvisResponse(
                response="Sir, I apologize. The Groq service is not properly configured. Please check your API key.",
                sir_honorific=True,
                requires_auth=False
            )

        # Call Groq API
        message = client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": request.user_input}
            ],
            model="mixtral-8x7b-32768",  # Fast and free model
            temperature=0.7,
            max_tokens=512,
            top_p=1,
            stream=False,
        )

        answer = message.choices[0].message.content

        return JarvisResponse(
            response=answer,
            sir_honorific=True,
            requires_auth=False
        )

    except Exception as e:
        error_msg = str(e)
        print(f"❌ Error: {error_msg}")
        return JarvisResponse(
            response=f"Sir, I encountered an error: {error_msg}. Please try again.",
            sir_honorific=True,
            requires_auth=False
        )

@app.post("/device-control")
async def handle_device_control(request: JarvisQuery):
    """
    Handle device control requests (camera, lock, unlock)
    """
    action = request.action_type

    if action == "camera":
        return JarvisResponse(
            response="Sir, camera access requires authentication. Please provide your password.",
            requires_auth=True
        )
    elif action == "lock":
        return JarvisResponse(
            response="Sir, I am locking your device now.",
            requires_auth=False
        )
    elif action == "unlock":
        return JarvisResponse(
            response="Sir, device unlock requires password authentication for security.",
            requires_auth=True
        )
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Sir, I don't understand the action '{action}'."
        )

@app.post("/authenticate")
async def authenticate(request: PasswordRequest):
    """
    Authenticate user for sensitive operations
    """
    stored_password = os.getenv("JARVIS_PASSWORD", "1234")

    if request.password == stored_password:
        return {
            "authenticated": True,
            "message": f"Sir, authentication successful. Proceeding with {request.action}."
        }
    else:
        return {
            "authenticated": False,
            "message": "Sir, authentication failed. Access denied."
        }

@app.post("/test")
async def test_groq():
    """Test Groq connectivity"""
    try:
        if not client:
            return {"status": "error", "message": "Groq client not initialized"}

        test_message = client.chat.completions.create(
            messages=[{"role": "user", "content": "Say 'Hello, Sir!' in one sentence."}],
            model="mixtral-8x7b-32768",
            temperature=0.5,
            max_tokens=100,
        )

        return {
            "status": "success",
            "message": test_message.choices[0].message.content,
            "groq_working": True
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "groq_working": False
        }

if __name__ == "__main__":
    print("🚀 Starting Jarvis Backend Server (Groq Powered)...")
    print(f"📡 LLM Provider: {LLM_PROVIDER}")
    print(f"🔑 API Key Status: {'✅ Connected' if GROQ_API_KEY else '❌ Missing'}")
    print("📚 Visit: http://localhost:8000/docs for API documentation")
    print("🧪 Test Groq: curl http://localhost:8000/test")
    print("")
    uvicorn.run(app, host="0.0.0.0", port=8000)
