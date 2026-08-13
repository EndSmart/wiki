from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app import models, schemas
from app.auth import get_current_user

router = APIRouter(prefix="/sessions", tags=["sessions"])

def _success(data=None, message="success"):
    return {"code": 200, "message": message, "data": data}

@router.post("")
def create_session(
    session: schemas.SessionCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建 Session"""
    db_session = models.Session(
        user_id=current_user.id,
        title=session.title,
        description=session.description,
    )
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return _success(db_session)

@router.get("")
def list_sessions(
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取当前用户的 Session 列表"""
    query = db.query(models.Session).filter(models.Session.user_id == current_user.id)
    if status:
        query = query.filter(models.Session.status == status)
    
    total = query.count()
    sessions = query.order_by(models.Session.created_at.desc()) \
                    .offset((page - 1) * page_size).limit(page_size).all()
    
    items = []
    for s in sessions:
        doc_count = db.query(models.Document).filter(models.Document.session_id == s.id).count()
        items.append({
            "id": s.id,
            "title": s.title,
            "description": s.description,
            "user_id": s.user_id,
            "source_type": s.source_type,
            "status": s.status,
            "created_at": s.created_at.isoformat() if s.created_at else None,
            "updated_at": s.updated_at.isoformat() if s.updated_at else None,
            "document_count": doc_count,
        })
    
    return _success({
        "total": total,
        "items": items,
        "page": page,
        "page_size": page_size,
    })

@router.get("/{session_id}")
def get_session(
    session_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取 Session 详情"""
    session = db.query(models.Session).filter(
        models.Session.id == session_id,
        models.Session.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    doc_count = db.query(models.Document).filter(models.Document.session_id == session.id).count()
    s_data = schemas.SessionResponse.model_validate(session)
    s_data.document_count = doc_count
    return _success(s_data.model_dump())

@router.put("/{session_id}")
def update_session(
    session_id: int,
    update: schemas.SessionUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新 Session"""
    session = db.query(models.Session).filter(
        models.Session.id == session_id,
        models.Session.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    update_data = update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(session, field, value)
    
    db.commit()
    db.refresh(session)
    return _success(session)

@router.delete("/{session_id}")
def delete_session(
    session_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除 Session"""
    session = db.query(models.Session).filter(
        models.Session.id == session_id,
        models.Session.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    db.delete(session)
    db.commit()
    return _success(message="Session deleted")

@router.post("/{session_id}/documents")
def create_document_from_session(
    session_id: int,
    title: str,
    content: str = "",
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """从 Session 创建文档"""
    session = db.query(models.Session).filter(
        models.Session.id == session_id,
        models.Session.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    doc = models.Document(
        session_id=session_id,
        user_id=current_user.id,
        title=title,
        content=content,
        word_count=len(content),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return _success(doc)
