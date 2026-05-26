# 🤖 AI Hackathon — Reusable Auth Module

A **complete, production-ready authentication system** for AI/LLM hackathons.
FastAPI backend · Streamlit frontend · SQLite · JWT · Roles · Docker-ready.

---

## ⚠️ Windows Setup — Read This First

### Python Version

> **Use Python 3.11 or 3.12. Do NOT use Python 3.13 or 3.14.**

Python 3.14 is too new — `pydantic-core` has no pre-built wheel and fails to compile from source (requires Rust + Visual C++ build tools). Python 3.11 has pre-built wheels for everything and is the safest choice for AI/ML hackathons.

**Download Python 3.11:** https://www.python.org/downloads/release/python-3119/
→ Pick **"Windows installer (64-bit)"**
→ During install, check **"Add python.exe to PATH"**

Verify after install (open a **new** terminal):

```bash
py -3.11 --version
# Python 3.11.x
```

---

## ⚡ Quick Start (Windows)

### 1. Create virtual environment with Python 3.11

```bash
cd D:\project
py -3.11 -m venv venv
venv\Scripts\activate
```

Your prompt should now show `(venv)` — always activate before running anything.

### 2. Install dependencies

```bash
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt
```

### 3. Set environment variables

```bash
copy .env.example .env
```

Open `.env` and change `SECRET_KEY` to any long random string.

### 4. Run the backend

```bash
# With venv active, from D:\project\
python -m uvicorn backend.main:app --reload --port 8000
```

> ⚠️ Always use `python -m uvicorn`, not just `uvicorn`.
> If you type `uvicorn` alone and get _"not recognized"_, it means the Scripts folder
> isn't on your PATH — `python -m uvicorn` bypasses that entirely.

### 5. Run the frontend

Open a **second terminal**, activate venv, then:

```bash
cd D:\project
venv\Scripts\activate
set PYTHONPATH=D:\project
streamlit run frontend/app.py
```

> ⚠️ The `set PYTHONPATH` line is required on Windows. Without it you get:
> `ModuleNotFoundError: No module named 'frontend'`
> This happens because Streamlit runs scripts in isolation and doesn't know
> where your project root is.

### 6. Open in browser

| Service   | URL                          |
| --------- | ---------------------------- |
| Streamlit | http://localhost:8501        |
| API Docs  | http://localhost:8000/docs   |
| Health    | http://localhost:8000/health |

---

## 🔁 Every Time You Work on This Project

```bash
# Terminal 1 — Backend
cd D:\project
venv\Scripts\activate
python -m uvicorn backend.main:app --reload --port 8000

# Terminal 2 — Frontend
cd D:\project
venv\Scripts\activate
set PYTHONPATH=D:\project
streamlit run frontend/app.py
```

---

## 🐧 Quick Start (Mac / Linux)

```bash
cd project/
python3.11 -m venv venv
source venv/bin/activate

pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt

cp .env.example .env
# edit .env and set SECRET_KEY

# Terminal 1
python -m uvicorn backend.main:app --reload --port 8000

# Terminal 2
PYTHONPATH=. streamlit run frontend/app.py
```

---

## 🐳 Docker (Skip All of the Above)

If you have Docker Desktop installed, this is the easiest option on Windows:

```bash
cd D:\project
copy .env.example .env    # edit SECRET_KEY first
docker-compose up --build
```

Everything starts automatically. No Python version issues, no PATH issues.

Stop with:

```bash
docker-compose down
```

---

## 📁 Folder Structure

```
project/
│
├── backend/
│   ├── main.py                  # FastAPI app, CORS, routes
│   ├── routes/
│   │   ├── auth.py              # /auth/* endpoints
│   │   ├── users.py             # /users/* admin endpoints
│   │   └── ai.py                # /ai/* — plug your LLM here
│   ├── models/
│   │   └── user.py              # SQLAlchemy ORM model
│   ├── schemas/
│   │   └── user.py              # Pydantic request/response schemas
│   ├── database/
│   │   └── db.py                # Engine, session, Base, get_db()
│   ├── services/
│   │   └── user_service.py      # Business logic (DB operations)
│   ├── auth/
│   │   ├── jwt_handler.py       # JWT create/decode
│   │   └── dependencies.py      # FastAPI auth dependencies
│   ├── utils/
│   │   ├── config.py            # Pydantic settings (.env reader)
│   │   └── hashing.py           # bcrypt password hashing
│   └── requirements.txt
│
├── frontend/
│   ├── app.py                   # Login page (entry point)
│   ├── pages/
│   │   ├── register.py          # Registration page
│   │   ├── dashboard.py         # Protected dashboard
│   │   ├── ai_chat.py           # AI chat interface
│   │   ├── profile.py           # Change password / settings
│   │   └── admin.py             # Admin panel (admin role only)
│   ├── components/
│   │   └── ui.py                # Sidebar, banners, stat cards
│   ├── utils/
│   │   ├── api_client.py        # All API calls centralised
│   │   └── session.py           # Session state management
│   └── requirements.txt
│
├── .env.example                 # Copy to .env and fill in
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
└── README.md
```

---

## 🔌 API Endpoints

### Authentication

| Method | Endpoint                | Auth | Description                         |
| ------ | ----------------------- | ---- | ----------------------------------- |
| POST   | `/auth/register`        | ❌   | Create a new account                |
| POST   | `/auth/login`           | ❌   | Login, receive JWT tokens           |
| GET    | `/auth/me`              | ✅   | Get current user profile            |
| POST   | `/auth/refresh`         | ❌   | Exchange refresh token → new access |
| POST   | `/auth/change-password` | ✅   | Change password                     |
| POST   | `/auth/logout`          | ✅   | Logout                              |

### Users (Admin only)

| Method | Endpoint              | Auth     | Description      |
| ------ | --------------------- | -------- | ---------------- |
| GET    | `/users/`             | 🛡 Admin | List all users   |
| GET    | `/users/{id}`         | ✅       | Get user by ID   |
| POST   | `/users/{id}/promote` | 🛡 Admin | Promote to Admin |
| DELETE | `/users/{id}`         | 🛡 Admin | Deactivate user  |

### AI (Plug your LLM here)

| Method | Endpoint     | Auth | Description             |
| ------ | ------------ | ---- | ----------------------- |
| POST   | `/ai/chat`   | ✅   | Send message to AI      |
| GET    | `/ai/status` | ✅   | AI service health check |

---

## 🔐 Authentication Flow

```
1. POST /auth/register          → account created
2. POST /auth/login             → { access_token, refresh_token }
3. Store tokens in session_state (Streamlit handles this)
4. Every protected request      → Authorization: Bearer <access_token>
5. Token expires                → POST /auth/refresh to get a new one
6. Logout                       → client deletes tokens from session_state
```

---

## 🤖 Integrating Your LLM

### Step 1 — Add your API key to `.env`

```env
OPENAI_API_KEY=sk-...
# or
GOOGLE_API_KEY=...
```

### Step 2 — Install your LLM library (venv must be active)

```bash
pip install openai
# or
pip install google-generativeai
# or
pip install langchain
```

### Step 3 — Replace the mock in `backend/routes/ai.py`

```python
# OpenAI example
import openai
from backend.utils.config import get_settings
import uuid

settings = get_settings()
client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)

@router.post("/chat")
def chat_with_ai(request: ChatRequest, current_user = Depends(get_current_user)):
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": request.message}]
    )
    return ChatResponse(
        reply=response.choices[0].message.content,
        conversation_id=request.conversation_id or str(uuid.uuid4())
    )
```

The Streamlit `ai_chat.py` page already calls this endpoint — no frontend changes needed.

---

## 🔑 How to Protect a New Route

```python
# backend/routes/my_feature.py
from fastapi import APIRouter, Depends
from backend.auth.dependencies import get_current_user, require_admin
from backend.models.user import User

router = APIRouter(prefix="/my-feature", tags=["My Feature"])

@router.get("/data")
def get_data(current_user: User = Depends(get_current_user)):
    return {"user": current_user.username, "data": "..."}

@router.delete("/item/{id}")
def delete_item(id: int, admin: User = Depends(require_admin)):
    ...
```

Register it in `backend/main.py`:

```python
from backend.routes import my_feature
app.include_router(my_feature.router)
```

---

## 🗄 Switching to PostgreSQL

The default is SQLite (zero config). To use PostgreSQL later:

1. `pip install psycopg2-binary`
2. Update `.env`:
   ```env
   DATABASE_URL=postgresql://user:password@localhost:5432/hackathon_db
   ```
3. Restart — SQLAlchemy handles everything else.

---

## 🚨 Common Issues & Fixes

| Issue                                             | Cause                              | Fix                                                                 |
| ------------------------------------------------- | ---------------------------------- | ------------------------------------------------------------------- |
| `'uvicorn' is not recognized`                     | Scripts folder not on PATH         | Use `python -m uvicorn` instead                                     |
| `ModuleNotFoundError: No module named 'frontend'` | PYTHONPATH not set                 | Run `set PYTHONPATH=D:\project` before streamlit                    |
| `Failed building wheel for pydantic-core`         | Python 3.13 / 3.14 too new         | Install Python 3.11, recreate venv with `py -3.11 -m venv venv`     |
| `linker link.exe not found`                       | No Visual C++ build tools          | Switch to Python 3.11 (has pre-built wheels, no compiler needed)    |
| `No module named uvicorn`                         | Dependencies not installed in venv | Activate venv first, then `pip install -r backend/requirements.txt` |
| `422 Unprocessable Entity`                        | Request body doesn't match schema  | Check `/docs` for correct field names and types                     |
| `401 Unauthorized`                                | Token expired or missing           | Log in again; check Authorization header is `Bearer <token>`        |
| Streamlit shows "Backend not running"             | Backend not started                | Start `python -m uvicorn backend.main:app --reload` first           |
| SQLite locked error                               | Stale dev process                  | Kill all Python processes, restart backend                          |
| CORS error in browser                             | Streamlit URL not in allowlist     | Add `http://localhost:8501` to `ALLOWED_ORIGINS` in `.env`          |

---

## 🧪 Testing the API (curl / Postman)

```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"test@example.com\",\"username\":\"testuser\",\"password\":\"Password1\",\"confirm_password\":\"Password1\"}"

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"test@example.com\",\"password\":\"Password1\"}"

# Use token (replace TOKEN with value from login response)
curl http://localhost:8000/auth/me \
  -H "Authorization: Bearer TOKEN"
```

Or use the interactive docs at **http://localhost:8000/docs** — no curl needed.

---

## 🗺 Extension Roadmap

| Feature               | Where to add                                         |
| --------------------- | ---------------------------------------------------- |
| OpenAI / Gemini chat  | `backend/routes/ai.py`                               |
| File upload + parsing | New route with FastAPI `UploadFile`                  |
| RAG pipeline          | LangChain + ChromaDB in a new service                |
| WebSocket streaming   | `@app.websocket("/ws")` in `main.py`                 |
| Email verification    | Set `is_verified=False`, send link via SMTP          |
| Forgot password       | Time-limited reset token (same JWT pattern)          |
| Redis token blacklist | Store JWT ID on logout for true invalidation         |
| Analytics dashboard   | Log actions to an `events` table, chart in Streamlit |

---

## 📜 License

MIT — use freely in your hackathon. Good luck! 🚀
