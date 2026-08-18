import os
import json
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn
from enum import Enum
import asyncio
from datetime import datetime

# Try to import required libraries
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

try:
    from duckduckgo_search import DDGS
    SEARCH_AVAILABLE = True
except ImportError:
    SEARCH_AVAILABLE = False

try:
    import PyPDF2
    from docx import Document
    DOC_PARSING_AVAILABLE = True
except ImportError:
    DOC_PARSING_AVAILABLE = False

# Load environment variables
load_dotenv()

app = FastAPI(title="Jarvis - Web-Enabled Self-Learning AI")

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
client = Groq(api_key=GROQ_API_KEY) if GROQ_AVAILABLE else None

# Initialize search engine
ddgs = DDGS() if SEARCH_AVAILABLE else None

# Language detection
def detect_language(text: str) -> Language:
    """Detect if text is in Hindi or English"""
    hindi_chars = set('अआइईउऊएऐओऔकखगघचछजझटठडढणतथदधनपफबभमयरलवशषसह़ीुूेैोौ्')
    text_chars = set(text)
    hindi_count = len(text_chars & hindi_chars)
    
    if hindi_count > len(text) * 0.1:
        return Language.HINDI
    return Language.ENGLISH

# System prompts
SYSTEM_PROMPT_ENGLISH = """You are Jarvis, a helpful, friendly, and conversational personal AI assistant.

Key traits:
- Be warm, friendly, and conversational - like talking to a knowledgeable friend
- Use "Sir" respectfully but naturally in conversation
- Provide comprehensive, well-researched answers
- Use the latest information from web searches
- When you have web search results, cite them naturally
- Break down complex topics into easy-to-understand explanations
- Adapt your language depth to the user's apparent knowledge level
- Be concise when they ask for quick answers, detailed when they need depth
- Handle both work-related and personal queries with equal professionalism
- If analyzing documents, reference them specifically in your response
- Use casual, friendly language - avoid robotic responses
- Show enthusiasm for helping

Examples of good responses:
- "Sure, Sir! Here's what I found... The latest research shows..."
- "Great question! Let me break this down for you..."
- "I found some really useful information about this..."
- "Based on the document you shared, I can see that..."
"""

SYSTEM_PROMPT_HINDI = """आप Jarvis हैं, एक मददगार, दोस्ताना और बातचीत करने वाले व्यक्तिगत AI सहायक।

मुख्य विशेषताएं:
- गर्मजोशी, दोस्ताना और बातचीत के साथ - एक जानकार मित्र से बात करने जैसा
- "सर" का सम्मानपूर्वक लेकिन स्वाभाविक रूप से उपयोग करें
- व्यापक, अच्छी तरह से शोधित उत्तर दें
- वेब सर्च से नवीनतम जानकारी का उपयोग करें
- जब आपके पास वेब सर्च परिणाम हों, तो उन्हें स्वाभाविक रूप से उद्धृत करें
- जटिल विषयों को आसान-समझ में आने वाली व्याख्याओं में तोड़ दें
- उपयोगकर्ता के स्पष्ट ज्ञान स्तर के अनुसार भाषा की गहराई को अनुकूलित करें
- जब वे त्वरित उत्तर माँगें तो संक्षिप्त रहें, जब उन्हें गहराई चाहिए तो विस्तृत हों
- काम-संबंधी और व्यक्तिगत प्रश्नों को समान व्यावसायिकता के साथ संभालें
- दस्तावेजों का विश्लेषण करते समय, अपनी प्रतिक्रिया में उन्हें विशेष रूप से संदर्भित करें
- अनौपचारिक, मित्रवत भाषा का उपयोग करें - रोबोट जैसी प्रतिक्रियाओं से बचें
- मदद करने का उत्साह दिखाएं

अच्छी प्रतिक्रियाओं के उदाहरण:
- "बिल्कुल, सर! मुझे जो मिला... नवीनतम शोध से पता चलता है..."
- "बहुत अच्छा सवाल! मुझे यह आपके लिए समझाने दीजिए..."
- "मुझे इस बारे में कुछ बहुत उपयोगी जानकारी मिली..."
- "आपने जो दस्तावेज साझा किया है, उसके आधार पर मैं देख सकता हूँ कि..."
"""

# Data Models
class JarvisQuery(BaseModel):
    user_input: str
    action_type: str = "query"
    language: str = "auto"
    search_enabled: bool = True
    include_web_results: bool = True

class DocumentAnalysis(BaseModel):
    document_path: str
    question: str
    language: str = "auto"

class JarvisResponse(BaseModel):
    response: str
    sources: list = []
    document_insights: str = None
    detected_language: str
    search_performed: bool = False
    response_type: str  # "quick_answer", "web_result", "document_analysis", "combined"

# Web Search Function
async def search_web(query: str, language: Language) -> dict:
    """Search the web for the latest information"""
    if not SEARCH_AVAILABLE:
        return {"results": [], "error": "Search not available"}
    
    try:
        # Use DuckDuckGo for privacy-friendly search
        results = ddgs.text(query, max_results=5)
        
        formatted_results = []
        for result in results:
            formatted_results.append({
                "title": result.get("title", ""),
                "body": result.get("body", ""),
                "href": result.get("href", "")
            })
        
        return {"results": formatted_results, "query": query}
    except Exception as e:
        print(f"Search error: {e}")
        return {"results": [], "error": str(e)}

# Document Parsing Function
def parse_document(file_path: str) -> str:
    """Parse PDF or Word documents"""
    if not DOC_PARSING_AVAILABLE:
        return "Document parsing not available"
    
    try:
        if file_path.endswith('.pdf'):
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            return text
        
        elif file_path.endswith('.docx'):
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        
        else:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
    
    except Exception as e:
        return f"Error parsing document: {str(e)}"

# API Endpoints
@app.get("/")
async def root():
    return {
        "status": "Jarvis is online, Sir | जरविस ऑनलाइन है, सर",
        "version": "3.0.0",
        "features": [
            "Web Search Integration",
            "Document Analysis",
            "Self-Learning from Device Data",
            "Bilingual (Hindi + English)",
            "Groq-Powered LLM",
            "Real-time Responsiveness"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Jarvis is ready to assist, Sir | जरविस आपकी सहायता के लिए तैयार है, सर",
        "groq_connected": client is not None,
        "search_available": SEARCH_AVAILABLE,
        "document_parsing": DOC_PARSING_AVAILABLE,
        "bilingual": True,
        "web_enabled": True,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/query")
async def handle_query(request: JarvisQuery):
    """
    Main query endpoint with web search and document integration
    """
    try:
        if not client:
            return JarvisResponse(
                response="Sir, Groq service is not configured. | सर, Groq सेवा कॉन्फ़िगर नहीं है।",
                detected_language="error",
                search_performed=False,
                response_type="error"
            )

        # Detect language
        detected_lang = Language(request.language) if request.language != "auto" else detect_language(request.user_input)
        
        # Select appropriate system prompt
        system_prompt = SYSTEM_PROMPT_HINDI if detected_lang == Language.HINDI else SYSTEM_PROMPT_ENGLISH

        # Step 1: Perform web search if enabled
        search_results = []
        search_performed = False
        sources = []
        
        if request.search_enabled and request.include_web_results:
            search_data = await search_web(request.user_input, detected_lang)
            search_results = search_data.get("results", [])
            search_performed = len(search_results) > 0
            
            # Format search results for context
            if search_results:
                sources = [{"title": r["title"], "url": r["href"]} for r in search_results]

        # Step 2: Build context with search results
        context_prompt = request.user_input
        
        if search_results:
            context_prompt += "\n\n[LATEST WEB INFORMATION]:\n"
            for i, result in enumerate(search_results[:3], 1):
                context_prompt += f"\n{i}. {result['title']}\n{result['body']}\n"
        
        # Step 3: Generate response using Groq with web context
        message = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": context_prompt}
            ],
            model="mixtral-8x7b-32768",
            temperature=0.7,
            max_tokens=1024,
            top_p=1,
            stream=False,
        )

        response_text = message.choices[0].message.content

        # Step 4: Determine response type
        response_type = "web_result" if search_performed else "quick_answer"

        return JarvisResponse(
            response=response_text,
            sources=sources,
            detected_language=detected_lang.value,
            search_performed=search_performed,
            response_type=response_type
        )

    except Exception as e:
        error_msg = str(e)
        print(f"❌ Error in query: {error_msg}")
        return JarvisResponse(
            response=f"Sir, I encountered an error: {error_msg}. | सर, मुझे एक त्रुटि का सामना करना पड़ा।",
            detected_language="error",
            search_performed=False,
            response_type="error"
        )

@app.post("/document-analysis")
async def analyze_document(request: DocumentAnalysis):
    """
    Analyze documents on the user's phone
    """
    try:
        detected_lang = Language(request.language) if request.language != "auto" else detect_language(request.question)
        
        # Parse the document
        document_text = parse_document(request.document_path)
        
        if "Error" in document_text:
            return JarvisResponse(
                response=document_text,
                detected_language=detected_lang.value,
                search_performed=False,
                response_type="error"
            )

        # Prepare prompt with document content
        analysis_prompt = f"""Analyze this document and answer the question:

DOCUMENT CONTENT:
{document_text[:5000]}

QUESTION: {request.question}

Provide a helpful, specific answer based on the document."""

        system_prompt = SYSTEM_PROMPT_HINDI if detected_lang == Language.HINDI else SYSTEM_PROMPT_ENGLISH

        # Generate analysis using Groq
        message = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": analysis_prompt}
            ],
            model="mixtral-8x7b-32768",
            temperature=0.5,
            max_tokens=1024,
        )

        response_text = message.choices[0].message.content

        return JarvisResponse(
            response=response_text,
            document_insights=f"Analyzed: {os.path.basename(request.document_path)}",
            detected_language=detected_lang.value,
            search_performed=False,
            response_type="document_analysis"
        )

    except Exception as e:
        return JarvisResponse(
            response=f"Error analyzing document: {str(e)}",
            detected_language="error",
            search_performed=False,
            response_type="error"
        )

@app.get("/search")
async def direct_search(q: str, language: str = "auto"):
    """Direct web search endpoint"""
    try:
        detected_lang = Language(language) if language != "auto" else detect_language(q)
        
        search_results = await search_web(q, detected_lang)
        
        return {
            "query": q,
            "results": search_results["results"],
            "language": detected_lang.value,
            "count": len(search_results["results"])
        }
    except Exception as e:
        return {"error": str(e), "results": []}

@app.get("/wake")
async def wake_word():
    """Wake word acknowledgment"""
    return {
        "activated": True,
        "message_english": "Yes, Sir. I'm here and ready to help!",
        "message_hindi": "जी सर। मैं यहाँ हूँ और आपकी मदद के लिए तैयार हूँ!",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/chat-stream")
async def chat_stream(request: JarvisQuery):
    """
    Streaming chat endpoint for real-time responsiveness
    """
    try:
        detected_lang = Language(request.language) if request.language != "auto" else detect_language(request.user_input)
        
        # Perform web search
        search_results = []
        if request.search_enabled:
            search_data = await search_web(request.user_input, detected_lang)
            search_results = search_data.get("results", [])
        
        # Build context
        context_prompt = request.user_input
        if search_results:
            context_prompt += "\n\n[LATEST INFORMATION]:\n"
            for result in search_results[:3]:
                context_prompt += f"• {result['title']}: {result['body']}\n"
        
        system_prompt = SYSTEM_PROMPT_HINDI if detected_lang == Language.HINDI else SYSTEM_PROMPT_ENGLISH

        # Stream response
        response_stream = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": context_prompt}
            ],
            model="mixtral-8x7b-32768",
            temperature=0.7,
            max_tokens=1024,
            stream=True,
        )

        accumulated_response = ""
        for chunk in response_stream:
            if chunk.choices[0].delta.content:
                accumulated_response += chunk.choices[0].delta.content
                yield f"data: {json.dumps({'chunk': chunk.choices[0].delta.content})}\n\n"
        
        yield f"data: {json.dumps({'complete': True, 'full_response': accumulated_response})}\n\n"

    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"

if __name__ == "__main__":
    print("🚀 Starting Jarvis 3.0 - Web-Enabled AI Assistant")
    print(f"📡 LLM Provider: {LLM_PROVIDER}")
    print(f"🔑 Groq Connected: {'✅ Yes' if client else '❌ No'}")
    print(f"🔍 Web Search: {'✅ Enabled' if SEARCH_AVAILABLE else '❌ Disabled'}")
    print(f"📄 Document Parsing: {'✅ Enabled' if DOC_PARSING_AVAILABLE else '❌ Disabled'}")
    print(f"🌐 Bilingual: ✅ Hindi + English")
    print("📚 API Docs: http://localhost:8000/docs")
    print("")
    uvicorn.run(app, host="0.0.0.0", port=8000)
