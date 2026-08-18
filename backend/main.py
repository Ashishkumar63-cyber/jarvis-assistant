from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import openai
import uvicorn

# Load environment variables
load_dotenv()

app = FastAPI(title="Jarvis API")

# Configure LLM
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("No API key found. Set OPENAI_API_KEY or GROQ_API_KEY in .env")

if LLM_PROVIDER == "openai":
    openai.api_key = API_KEY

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

Examples of good responses:
- "Yes, Sir. Here's a comprehensive explanation..."
- "Sir, I'd recommend considering these perspectives..."
- "Of course, Sir. Let me break this down step by step..."
- "Sir, this is a fascinating question. Here's my analysis..."
"""

# Data Models
class JarvisQuery(BaseModel):
    user_input: str
    action_type: str = "query"  # query, camera, lock, unlock

class PasswordRequest(BaseModel):
    password: str
    action: str

class JarvisResponse(BaseModel):
    response: str
    sir_honorific: bool = True
    requires_auth: bool = False

# Endpoints
@app.get("/")
async def root():
    return {"status": "Jarvis is online, Sir", "version": "1.0.0"}

@app.post("/query")
async def handle_query(request: JarvisQuery):
    """
    Main query endpoint - processes user input and returns AI response
    """
    try:
        if LLM_PROVIDER == "openai":
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": request.user_input}
                ],
                temperature=0.7,
                max_tokens=500
            )
            answer = response['choices'][0]['message']['content']
        else:
            # Fallback response if API fails
            answer = f"Sir, I received your query about '{request.user_input}'. My apologies, but I'm currently unable to process this. Please try again."
        
        return JarvisResponse(
            response=answer,
            sir_honorific=True,
            requires_auth=False
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Sir, I encountered an error: {str(e)}"
        )

@app.post("/device-control")
async def handle_device_control(request: JarvisQuery):
    """
    Handle device control requests (camera, lock, unlock)
    Requires password authentication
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
    Note: In production, use hashed passwords
    """
    stored_password = os.getenv("JARVIS_PASSWORD", "1234")  # Default for testing
    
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

@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {"status": "healthy", "message": "Jarvis is ready to serve, Sir"}

@app.get("/wake")
async def wake_word():
    """
    Wake word acknowledgment
    """
    return {"activated": True, "message": "Yes, Sir. I am listening."}

if __name__ == "__main__":
    print("🚀 Starting Jarvis Backend Server...")
    print(f"📡 LLM Provider: {LLM_PROVIDER}")
    print("✅ Visit: http://localhost:8000/docs for API documentation")
    uvicorn.run(app, host="0.0.0.0", port=8000)
