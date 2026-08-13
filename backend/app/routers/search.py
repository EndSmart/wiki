from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app import models
from app.auth import get_current_user

router = APIRouter(prefix="/search", tags=["search"])

@router.get("")
def search_documents(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    type: Optional[str] = Query("all", description="搜索类型: all, document, session, block"),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """全文搜索（仅搜索当前用户的内容）"""
    results = []
    
    # 搜索文档标题和内容
    if type in ["all", "document"]:
        docs = db.query(models.Document).filter(
            models.Document.user_id == current_user.id,
            (models.Document.title.contains(q)) | 
            (models.Document.content.contains(q))
        ).limit(20).all()
        
        for doc in docs:
            content = doc.content or ""
            idx = content.lower().find(q.lower())
            if idx >= 0:
                start = max(0, idx - 50)
                end = min(len(content), idx + 150)
                highlight = f"...{content[start:end]}..."
            else:
                highlight = content[:200] + "..." if len(content) > 200 else content
            
            results.append({
                "id": doc.id,
                "title": doc.title,
                "content": highlight,
                "type": "document",
                "score": 1.0,
                "highlight": highlight,
            })
    
    # 搜索 Session
    if type in ["all", "session"]:
        sessions = db.query(models.Session).filter(
            models.Session.user_id == current_user.id,
            (models.Session.title.contains(q)) | 
            (models.Session.description.contains(q))
        ).limit(20).all()
        
        for session in sessions:
            results.append({
                "id": session.id,
                "title": session.title,
                "content": session.description or "",
                "type": "session",
                "score": 0.9,
                "highlight": session.description or "",
            })
    
    # 搜索 Block
    if type in ["all", "block"]:
        blocks = db.query(models.Block).join(models.Document).filter(
            models.Document.user_id == current_user.id,
            models.Block.content.contains(q)
        ).limit(20).all()
        
        for block in blocks:
            content = block.content or ""
            idx = content.lower().find(q.lower())
            if idx >= 0:
                start = max(0, idx - 50)
                end = min(len(content), idx + 150)
                highlight = f"...{content[start:end]}..."
            else:
                highlight = content[:200] + "..." if len(content) > 200 else content
            
            results.append({
                "id": block.id,
                "title": f"Block in Document #{block.document_id}",
                "content": highlight,
                "type": "block",
                "score": 0.8,
                "highlight": highlight,
            })
    
    # 按分数排序
    results.sort(key=lambda x: x["score"], reverse=True)
    
    return {
        "code": 200,
        "data": {
            "query": q,
            "total": len(results),
            "results": results,
        }
    }
