import os
from datetime import datetime
from enum import Enum
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq

load_dotenv()

app = FastAPI(title="JARVIS AI", version="4.0.0")
API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("JARVIS_MODEL", "groq/compound")
client = Groq(api_key=API_KEY) if API_KEY else None

class Language(str, Enum):
    ENGLISH = "en"
    HINDI = "hi"

class Query(BaseModel):
    user_input: str
    language: str = "auto"
    search_enabled: bool = True
    include_web_results: bool = True
    history: list[dict] = []

class DocumentQuery(BaseModel):
    document_path: str
    question: str
    language: str = "auto"

EN_PROMPT = """You are JARVIS, a bilingual personal AI assistant. Be helpful, concise and natural. Address the user as Sir when appropriate. You can answer in English, Hindi or Hinglish. For current facts, use the available real-time web tools when enabled. Never claim you performed an action you did not perform. Respect privacy: only use data explicitly supplied by the user or permissions granted by the app."""
HI_PROMPT = """आप JARVIS हैं, एक bilingual personal AI assistant। स्वाभाविक, मददगार और स्पष्ट जवाब दें। जरूरत हो तो उपयोगकर्ता को 'सर' कहें। हिंदी, English या Hinglish में जवाब दें। वर्तमान जानकारी के लिए उपलब्ध real-time web tools का उपयोग करें। जो काम वास्तव में नहीं किया उसे किया हुआ न बताएं। Privacy का सम्मान करें और केवल user द्वारा दिए गए data या explicitly granted permissions का उपयोग करें।"""

def detect_language(text: str) -> Language:
    return Language.HINDI if any("\u0900" <= c <= "\u097F" for c in text) else Language.ENGLISH

def answer_with_ai(user_input: str, language: Language, history: list[dict] | None = None):
    if not client:
        return "JARVIS backend is ready, but GROQ_API_KEY is not configured yet."
    messages = [{"role": "system", "content": HI_PROMPT if language == Language.HINDI else EN_PROMPT}]
    for item in (history or [])[-8:]:
        if item.get("q") and item.get("a"):
            messages.append({"role": "user", "content": str(item["q"])})
            messages.append({"role": "assistant", "content": str(item["a"])})
    messages.append({"role": "user", "content": user_input})
    result = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.5,
        max_completion_tokens=2048,
    )
    return result.choices[0].message.content or "I could not generate a response, Sir."

@app.get("/")
async def root():
    return {"name": "JARVIS", "version": "4.0.0", "status": "online", "ai_configured": client is not None}

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "ai_configured": client is not None,
        "model": MODEL,
        "bilingual": True,
        "web_enabled": MODEL.startswith("groq/compound"),
        "timestamp": datetime.now().isoformat(),
    }

@app.post("/query")
async def query(request: Query):
    language = detect_language(request.user_input) if request.language == "auto" else Language(request.language)
    try:
        text = answer_with_ai(request.user_input, language, request.history)
        return {
            "response": text,
            "detected_language": language.value,
            "search_performed": request.search_enabled and MODEL.startswith("groq/compound"),
            "response_type": "ai",
            "sources": [],
        }
    except Exception as exc:
        return {
            "response": f"JARVIS could not complete that request: {exc}",
            "detected_language": language.value,
            "search_performed": False,
            "response_type": "error",
            "sources": [],
        }

@app.post("/document-analysis")
async def document_analysis(request: DocumentQuery):
    language = detect_language(request.question) if request.language == "auto" else Language(request.language)
    path = Path(request.document_path)
    try:
        if not path.exists():
            return {"response": "The document was not found.", "detected_language": language.value, "response_type": "error"}
        text = ""
        if path.suffix.lower() == ".pdf":
            from PyPDF2 import PdfReader
            reader = PdfReader(str(path))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        elif path.suffix.lower() == ".docx":
            from docx import Document
            text = "\n".join(p.text for p in Document(str(path)).paragraphs)
        else:
            text = path.read_text(encoding="utf-8", errors="ignore")
        prompt = f"Answer the question using only this document.\n\nQUESTION: {request.question}\n\nDOCUMENT:\n{text[:20000]}"
        return {"response": answer_with_ai(prompt, language), "detected_language": language.value, "response_type": "document_analysis"}
    except Exception as exc:
        return {"response": f"Document analysis failed: {exc}", "detected_language": language.value, "response_type": "error"}
