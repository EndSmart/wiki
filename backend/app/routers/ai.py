from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.auth import get_current_user
from app.services.llm_service import llm_service

router = APIRouter(prefix="/ai", tags=["ai"])

@router.post("/summarize/{doc_id}")
def summarize_document(
    doc_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """为文档生成 AI 摘要"""
    doc = db.query(models.Document).filter(
        models.Document.id == doc_id,
        models.Document.user_id == current_user.id
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    result = llm_service.summarize(doc.content, doc.title)
    
    return {
        "code": 200,
        "data": {
            "document_id": doc.id,
            "title": doc.title,
            "summary": result["summary"],
            "keywords": result["keywords"],
            "key_points": result["key_points"],
            "source": result["source"],
        }
    }

@router.post("/suggest-title")
def suggest_title(
    content: str,
    current_user: models.User = Depends(get_current_user)
):
    """根据内容建议标题"""
    title = llm_service.suggest_title(content)
    return {
        "code": 200,
        "data": {"title": title}
    }

@router.get("/status")
def ai_status():
    """检查 AI 服务状态"""
    from app.config import get_settings
    settings = get_settings()
    return {
        "code": 200,
        "data": {
            "available": bool(settings.LLM_API_KEY),
            "model": settings.LLM_MODEL if settings.LLM_API_KEY else None,
            "source": "llm" if settings.LLM_API_KEY else "local",
        }
    }
