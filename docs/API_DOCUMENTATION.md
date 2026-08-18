# Jarvis API Documentation

## Base URL
```
http://localhost:8000
```

## Endpoints

### 1. Health Check

**GET** `/health`

Check if backend is running.

**Response:**
```json
{
  "status": "healthy",
  "message": "Jarvis is ready to serve, Sir"
}
```

---

### 2. Wake Word Acknowledgment

**GET** `/wake`

Acknowledge wake word activation.

**Response:**
```json
{
  "activated": true,
  "message": "Yes, Sir. I am listening."
}
```

---

### 3. Query Processing

**POST** `/query`

Process natural language queries using LLM.

**Request Body:**
```json
{
  "user_input": "What is the capital of France?",
  "action_type": "query"
}
```

**Response:**
```json
{
  "response": "Sir, the capital of France is Paris. It is the largest city in France and serves as the country's political, cultural, and economic center.",
  "sir_honorific": true,
  "requires_auth": false
}
```

**Possible Actions:**
- `query` - General question/conversation
- `camera` - Access camera (requires auth)
- `lock` - Lock device
- `unlock` - Unlock device (requires auth)

---

### 4. Device Control

**POST** `/device-control`

Handle device-specific operations.

**Request Body:**
```json
{
  "user_input": "Take a photo",
  "action_type": "camera"
}
```

**Response (Camera):**
```json
{
  "response": "Sir, camera access requires authentication. Please provide your password.",
  "requires_auth": true
}
```

**Response (Lock):**
```json
{
  "response": "Sir, I am locking your device now.",
  "requires_auth": false
}
```

**Response (Unlock):**
```json
{
  "response": "Sir, device unlock requires password authentication for security.",
  "requires_auth": true
}
```

---

### 5. Authentication

**POST** `/authenticate`

Verify user password for sensitive operations.

**Request Body:**
```json
{
  "password": "your_password_here",
  "action": "unlock"
}
```

**Successful Response:**
```json
{
  "authenticated": true,
  "message": "Sir, authentication successful. Proceeding with unlock."
}
```

**Failed Response:**
```json
{
  "authenticated": false,
  "message": "Sir, authentication failed. Access denied."
}
```

---

## Error Handling

### 500 Internal Server Error

```json
{
  "detail": "Sir, I encountered an error: [error details]"
}
```

### 400 Bad Request

```json
{
  "detail": "Sir, I don't understand the action 'unknown_action'."
}
```

---

## Example Usage with cURL

### Test Backend
```bash
curl http://localhost:8000/health
```

### Ask a Question
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"user_input": "Explain photosynthesis", "action_type": "query"}'
```

### Request Camera Access
```bash
curl -X POST http://localhost:8000/device-control \
  -H "Content-Type: application/json" \
  -d '{"user_input": "Take a photo", "action_type": "camera"}'
```

### Authenticate
```bash
curl -X POST http://localhost:8000/authenticate \
  -H "Content-Type: application/json" \
  -d '{"password": "1234", "action": "unlock"}'
```

---

## Response Models

### JarvisResponse
```python
class JarvisResponse(BaseModel):
    response: str          # The actual response text
    sir_honorific: bool    # Always True (Jarvis addresses as "Sir")
    requires_auth: bool    # Whether authentication is needed
```

### JarvisQuery
```python
class JarvisQuery(BaseModel):
    user_input: str        # User's query or command
    action_type: str       # Type of action (default: "query")
```

### PasswordRequest
```python
class PasswordRequest(BaseModel):
    password: str          # User's password
    action: str            # Action being authenticated for
```

---

## Rate Limiting

Currently no rate limiting is implemented. In production, add:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/query")
@limiter.limit("10/minute")
async def handle_query(request: JarvisQuery):
    ...
```

---

## Testing

### Interactive API Documentation

When backend is running, visit:
```
http://localhost:8000/docs
```

This opens Swagger UI where you can test all endpoints interactively.

---

## Security Considerations

⚠️ **Important for Production:**

1. **Never hardcode passwords** - Use environment variables
2. **Hash passwords** - Use bcrypt or similar
3. **HTTPS only** - In production, use SSL/TLS
4. **API Key validation** - Always verify API keys
5. **Rate limiting** - Prevent brute force attacks
6. **CORS policy** - Restrict cross-origin requests
7. **Input validation** - Sanitize all user input

---

## Deployment

For production deployment:

```bash
# Use Gunicorn + Uvicorn
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```
