# backend/routes/ai.py
# ─────────────────────────────────────────────
# 🤖 AI feature routes — EXTEND THIS for your hackathon problem
# All routes here are protected (require valid JWT)
# ─────────────────────────────────────────────
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from backend.auth.dependencies import get_current_user
from backend.models.user import User

router = APIRouter(prefix="/ai", tags=["AI Features"])


# ── Request/Response schemas for AI ──────────────────────────────
class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None    # for multi-turn chat sessions


class ChatResponse(BaseModel):
    reply: str
    conversation_id: str


# ── Example protected AI endpoint ─────────────────────────────────
@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Send a message to the AI (protected)",
)
def chat_with_ai(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),    # 🔒 auth required
):
    """
    🚀 REPLACE THE BODY BELOW with your LLM integration.

    Example integrations:
    - OpenAI: client.chat.completions.create(...)
    - Gemini: genai.GenerativeModel(...).generate_content(...)
    - LangChain: chain.invoke(...)
    - RAG: retriever.get_relevant_documents(...) then LLM
    """
    # ── TODO: plug in your LLM here ──────────────────────────────
    mock_reply = (
        f"Hello {current_user.username}! "
        f"You said: '{request.message}'. "
        "Replace this with your real LLM call."
    )
    # ─────────────────────────────────────────────────────────────

    import uuid
    return ChatResponse(
        reply=mock_reply,
        conversation_id=request.conversation_id or str(uuid.uuid4()),
    )


@router.get(
    "/status",
    summary="Check AI service status (protected)",
)
def ai_status(current_user: User = Depends(get_current_user)):
    """Health check for the AI module — useful for the Streamlit dashboard."""
    return {
        "status": "ready",
        "user": current_user.username,
        "message": "AI service is running. Plug in your LLM!",
    }
