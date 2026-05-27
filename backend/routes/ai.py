from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from pydantic import BaseModel
import uuid

from backend.auth.dependencies import get_current_user, require_admin
from backend.models.user import User

from backend.services.csv_service import process_csv, generate_csv_summary
from backend.services.pdf_service import process_pdf
from backend.services.image_service import process_image
from backend.services.rag_service import add_documents_to_rag, query_rag
from backend.services.analytics_service import analyze_reviews
from backend.services.hallucination_guard import validate_response
from backend.models.user import UserRole

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB limit

router = APIRouter(prefix="/ai", tags=["AI Features"])

class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None

class ChatResponse(BaseModel):
    reply: str
    conversation_id: str

@router.post("/chat", response_model=ChatResponse, summary="Send a message to the AI (protected)")
def chat_with_ai(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        raw_reply = query_rag(request.message, str(current_user.id))
        safe_reply = validate_response(raw_reply, request.message)
        
        return ChatResponse(
            reply=safe_reply,
            conversation_id=request.conversation_id or str(uuid.uuid4()),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload/csv", summary="Upload CSV for review analysis")
async def upload_csv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")
        
    if file.content_type not in ["text/csv", "application/vnd.ms-excel"]:
        raise HTTPException(status_code=400, detail="Invalid MIME type. Must be CSV.")

    content = await file.read()
    
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large. Maximum size is 10MB.")
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="File is empty.")
    success, msg, reviews = process_csv(content, file.filename)
    
    if not success:
        raise HTTPException(status_code=400, detail=msg)
        
    # Generate summary string for LLM
    csv_text = generate_csv_summary(reviews)
    
    # Analyze reviews
    analysis = analyze_reviews(csv_text)
    
    # Also add to RAG for QA
    add_documents_to_rag(csv_text, file.filename, str(current_user.id))
    
    return {"message": "CSV processed successfully", "analysis": analysis}


@router.post("/upload/pdf", summary="Upload PDF for RAG")
async def upload_pdf(
    file: UploadFile = File(...),
    current_user: User = Depends(require_admin)  # Enterprise Feature: Only Admins can upload to the global/shared knowledge base
):

    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
        
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Invalid MIME type. Must be PDF.")

    content = await file.read()
    
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large. Maximum size is 10MB.")
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="File is empty.")
    success, msg, text = process_pdf(content, file.filename)
    
    if not success:
        raise HTTPException(status_code=400, detail=msg)
        
    # Add to RAG
    add_documents_to_rag(text, file.filename, str(current_user.id))
    
    return {"message": f"PDF processed successfully. Added {len(text)} characters to knowledge base."}


@router.post("/upload/image", summary="Upload Image for analysis")
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    valid_extensions = (".png", ".jpg", ".jpeg")
    if not any(file.filename.lower().endswith(ext) for ext in valid_extensions):
        raise HTTPException(status_code=400, detail="Invalid image format")
        
    valid_mimes = ["image/png", "image/jpeg", "image/jpg"]
    if file.content_type not in valid_mimes:
        raise HTTPException(status_code=400, detail="Invalid MIME type. Must be an image.")

    content = await file.read()
    
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large. Maximum size is 10MB.")
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="File is empty.")
    success, msg, text = process_image(content, file.filename)
    
    if not success:
        raise HTTPException(status_code=400, detail=msg)
        
    # Add to RAG
    add_documents_to_rag(text, file.filename, str(current_user.id))
    
    return {"message": "Image processed successfully", "extracted_text": text}


@router.get("/status", summary="Check AI service status")
def ai_status(current_user: User = Depends(get_current_user)):
    return {
        "status": "ready",
        "user": current_user.username,
        "message": "AI service is running with RAG capabilities.",
    }
