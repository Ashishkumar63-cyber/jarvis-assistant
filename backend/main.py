import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn
from enum import Enum

# Try to import Groq and translation libraries
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    print("⚠️  Groq library not found. Install with: pip install groq")

try:
    from google.cloud import translate_v2
    GOOGLE_TRANSLATE_AVAILABLE = True
except ImportError:
    GOOGLE_TRANSLATE_AVAILABLE = False
    print("⚠️  Google Translate not available. Using fallback translation.")

# Load environment variables
load_dotenv()

app = FastAPI(title="Jarvis API - Bilingual (Hindi/English)")

# Language enum
class Language(str, Enum):
    ENGLISH = "en"
    HINDI = "hi"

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

# Simple Hindi-English detection
def detect_language(text: str) -> Language:
    """Detect if text is in Hindi or English"""
    hindi_chars = set('अआइईउऊएऐओऔकखगघचछजझटठडढणतथदधनपफबभमयरलवशषसह़ीुूेैोौ्')
    text_chars = set(text)
    
    hindi_count = len(text_chars & hindi_chars)
    
    # If significant Hindi characters found, it's Hindi
    if hindi_count > len(text) * 0.1:  # 10% threshold
        return Language.HINDI
    return Language.ENGLISH

# System prompts for both languages
SYSTEM_PROMPT_ENGLISH = """You are Jarvis, a personal AI assistant on a Redmi Pad 2 tablet.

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

SYSTEM_PROMPT_HINDI = """आप Jarvis हैं, एक व्यक्तिगत AI सहायक जो Redmi Pad 2 टैबलेट पर काम करता है।

मुख्य व्यवहारिक विशेषताएं:
- हर प्रतिक्रिया में उपयोगकर्ता को "सर" के रूप में संबोधित करें
- जटिल प्रश्नों के लिए विचारशील, शैक्षणिक प्रतिक्रियाएं प्रदान करें
- उच्च-क्रम की सोच और गहन विश्लेषण का समर्थन करें
- सम्मानपूर्वक, व्यावहारिक और सटीक रहें
- टैबलेट इंटरफेस के लिए प्रतिक्रियाओं को स्पष्ट रूप से प्रारूपित करें
- बौद्धिक जांच पर कोई कृत्रिम सीमा नहीं
- छात्रों को अवधारणाओं को गहराई से समझने में मदद करें
- प्रतिक्रियाएं संक्षिप्त लेकिन व्यापक रखें

उदाहरण:
- "जी सर। यहाँ एक व्यापक व्याख्या है..."
- "सर, मैं इन दृष्टिकोणों पर विचार करने की अनुशंसा करता हूँ..."
- "बिल्कुल, सर। मुझे इसे चरण दर चरण समझाने दीजिए..."
- "सर, यह एक आकर्षक प्रश्न है। यहाँ मेरा विश्लेषण है..."
"""

# Data Models
class JarvisQuery(BaseModel):
    user_input: str
    action_type: str = "query"
    language: str = "auto"  # auto, en, hi

class PasswordRequest(BaseModel):
    password: str
    action: str

class JarvisResponse(BaseModel):
    response: str
    sir_honorific: bool = True
    requires_auth: bool = False
    detected_language: str
    original_language: str

# API Endpoints
@app.get("/")
async def root():
    return {
        "status": "Jarvis is online, Sir | जरविस ऑनलाइन है, सर",
        "version": "2.0.0",
        "provider": "Groq",
        "languages": ["English", "Hindi"]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Jarvis is ready to serve, Sir | जरविस आपकी सेवा के लिए तैयार है, सर",
        "groq_connected": GROQ_API_KEY is not None,
        "bilingual": True
    }

@app.get("/wake")
async def wake_word():
    """Wake word acknowledgment in both languages"""
    return {
        "activated": True,
        "message_english": "Yes, Sir. I am listening.",
        "message_hindi": "जी सर। मैं सुन रहा हूँ।"
    }

@app.post("/query")
async def handle_query(request: JarvisQuery):
    """
    Main query endpoint - processes user input in Hindi or English using Groq LLM
    """
    try:
        if not client:
            return JarvisResponse(
                response="Sir, I apologize. The Groq service is not properly configured. | सर, मुझे खेद है। Groq सेवा सही से कॉन्फ़िगर नहीं है।",
                sir_honorific=True,
                requires_auth=False,
                detected_language="unknown",
                original_language="unknown"
            )

        # Detect language
        detected_lang = Language(request.language) if request.language != "auto" else detect_language(request.user_input)
        
        # Select appropriate system prompt
        system_prompt = SYSTEM_PROMPT_HINDI if detected_lang == Language.HINDI else SYSTEM_PROMPT_ENGLISH

        # Call Groq API
        message = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": request.user_input}
            ],
            model="mixtral-8x7b-32768",
            temperature=0.7,
            max_tokens=512,
            top_p=1,
            stream=False,
        )

        answer = message.choices[0].message.content

        return JarvisResponse(
            response=answer,
            sir_honorific=True,
            requires_auth=False,
            detected_language=detected_lang.value,
            original_language=detected_lang.value
        )

    except Exception as e:
        error_msg = str(e)
        print(f"❌ Error: {error_msg}")
        return JarvisResponse(
            response=f"Sir, I encountered an error: {error_msg}. Please try again. | सर, मुझे एक त्रुटि का सामना करना पड़ा। कृपया फिर से प्रयास करें।",
            sir_honorific=True,
            requires_auth=False,
            detected_language="error",
            original_language="unknown"
        )

@app.post("/translate")
async def translate_text(request: dict):
    """
    Translate text between Hindi and English
    request: {"text": "...", "source_language": "en", "target_language": "hi"}
    """
    try:
        text = request.get("text", "")
        source_lang = request.get("source_language", "en")
        target_lang = request.get("target_language", "hi")
        
        if not text:
            return {"error": "No text provided"}

        # For now, we'll use Groq to do the translation
        prompt = f"Translate this text from {source_lang.upper()} to {target_lang.upper()}: {text}\n\nProvide ONLY the translation, nothing else."
        
        message = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a professional translator. Provide accurate translations only."},
                {"role": "user", "content": prompt}
            ],
            model="mixtral-8x7b-32768",
            temperature=0.3,
            max_tokens=256,
        )

        translated_text = message.choices[0].message.content.strip()
        
        return {
            "original": text,
            "source_language": source_lang,
            "target_language": target_lang,
            "translated": translated_text
        }

    except Exception as e:
        return {
            "error": str(e),
            "original": text,
            "translated": "Translation service unavailable"
        }

@app.post("/device-control")
async def handle_device_control(request: JarvisQuery):
    """
    Handle device control requests (camera, lock, unlock)
    """
    action = request.action_type
    detected_lang = detect_language(request.user_input)

    if action == "camera":
        response_en = "Sir, camera access requires authentication. Please provide your password."
        response_hi = "सर, कैमरा एक्सेस के लिए प्रमाणीकरण आवश्यक है। कृपया अपना पासवर्ड प्रदान करें।"
        response = response_hi if detected_lang == Language.HINDI else response_en
        
        return JarvisResponse(
            response=response,
            requires_auth=True,
            detected_language=detected_lang.value,
            original_language=detected_lang.value
        )
    
    elif action == "lock":
        response_en = "Sir, I am locking your device now."
        response_hi = "सर, मैं अभी आपके डिवाइस को लॉक कर रहा हूँ।"
        response = response_hi if detected_lang == Language.HINDI else response_en
        
        return JarvisResponse(
            response=response,
            requires_auth=False,
            detected_language=detected_lang.value,
            original_language=detected_lang.value
        )
    
    elif action == "unlock":
        response_en = "Sir, device unlock requires password authentication for security."
        response_hi = "सर, सुरक्षा के लिए डिवाइस अनलॉक के लिए पासवर्ड प्रमाणीकरण आवश्यक है।"
        response = response_hi if detected_lang == Language.HINDI else response_en
        
        return JarvisResponse(
            response=response,
            requires_auth=True,
            detected_language=detected_lang.value,
            original_language=detected_lang.value
        )
    
    else:
        return HTTPException(
            status_code=400,
            detail=f"Sir, I don't understand the action '{action}'. | सर, मुझे यह क्रिया नहीं समझ आई।"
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
            "message_english": f"Sir, authentication successful. Proceeding with {request.action}.",
            "message_hindi": f"सर, प्रमाणीकरण सफल। {request.action} के साथ आगे बढ़ रहे हैं।"
        }
    else:
        return {
            "authenticated": False,
            "message_english": "Sir, authentication failed. Access denied.",
            "message_hindi": "सर, प्रमाणीकरण विफल। पहुंच अस्वीकृत।"
        }

@app.post("/test")
async def test_groq():
    """Test Groq connectivity with bilingual response"""
    try:
        if not client:
            return {"status": "error", "message": "Groq client not initialized"}

        test_message = client.chat.completions.create(
            messages=[
                {"role": "user", "content": "Say 'Hello, Sir!' in one sentence."}
            ],
            model="mixtral-8x7b-32768",
            temperature=0.5,
            max_tokens=100,
        )

        return {
            "status": "success",
            "message_english": test_message.choices[0].message.content,
            "groq_working": True,
            "bilingual": True
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "groq_working": False
        }

if __name__ == "__main__":
    print("🚀 Starting Jarvis Backend Server (Bilingual: Hindi/English)...")
    print(f"📡 LLM Provider: {LLM_PROVIDER}")
    print(f"🔑 API Key Status: {'✅ Connected' if GROQ_API_KEY else '❌ Missing'}")
    print("🌐 Languages: English (en) | Hindi (hi)")
    print("📚 Visit: http://localhost:8000/docs for API documentation")
    print("🧪 Test Groq: curl http://localhost:8000/test")
    print("")
    uvicorn.run(app, host="0.0.0.0", port=8000)
