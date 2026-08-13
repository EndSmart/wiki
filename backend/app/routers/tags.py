from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app import models, schemas
from app.auth import get_current_user

router = APIRouter(prefix="/tags", tags=["tags"])

def _success(data=None, message="success"):
    return {"code": 200, "message": message, "data": data}

@router.post("")
def create_tag(
    tag: schemas.TagCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建标签"""
    # 检查同名标签
    existing = db.query(models.Tag).filter(
        models.Tag.user_id == current_user.id,
        models.Tag.name == tag.name
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Tag already exists")
    
    new_tag = models.Tag(
        user_id=current_user.id,
        name=tag.name,
        color=tag.color or "#3b82f6",
    )
    db.add(new_tag)
    db.commit()
    db.refresh(new_tag)
    return _success(new_tag)

@router.get("")
def list_tags(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取当前用户的所有标签"""
    tags = db.query(models.Tag).filter(models.Tag.user_id == current_user.id).all()
    return _success(tags)

@router.get("/{tag_id}")
def get_tag(
    tag_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取标签详情"""
    tag = db.query(models.Tag).filter(
        models.Tag.id == tag_id,
        models.Tag.user_id == current_user.id
    ).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    return _success(tag)

@router.put("/{tag_id}")
def update_tag(
    tag_id: int,
    update: schemas.TagCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新标签"""
    tag = db.query(models.Tag).filter(
        models.Tag.id == tag_id,
        models.Tag.user_id == current_user.id
    ).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    
    tag.name = update.name
    tag.color = update.color or tag.color
    db.commit()
    db.refresh(tag)
    return _success(tag)

@router.delete("/{tag_id}")
def delete_tag(
    tag_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除标签"""
    tag = db.query(models.Tag).filter(
        models.Tag.id == tag_id,
        models.Tag.user_id == current_user.id
    ).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    
    db.delete(tag)
    db.commit()
    return _success(message="Tag deleted")

@router.post("/documents/{doc_id}/tags/{tag_id}")
def add_tag_to_document(
    doc_id: int,
    tag_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """为文档添加标签"""
    # 验证文档所有权
    doc = db.query(models.Document).filter(
        models.Document.id == doc_id,
        models.Document.user_id == current_user.id
    ).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # 验证标签所有权
    tag = db.query(models.Tag).filter(
        models.Tag.id == tag_id,
        models.Tag.user_id == current_user.id
    ).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    
    # 检查是否已关联
    existing = db.query(models.DocumentTag).filter(
        models.DocumentTag.document_id == doc_id,
        models.DocumentTag.tag_id == tag_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Tag already added to document")
    
    doc_tag = models.DocumentTag(document_id=doc_id, tag_id=tag_id)
    db.add(doc_tag)
    db.commit()
    
    return _success(message="Tag added to document")

@router.delete("/documents/{doc_id}/tags/{tag_id}")
def remove_tag_from_document(
    doc_id: int,
    tag_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """移除文档的标签"""
    # 验证文档所有权
    doc = db.query(models.Document).filter(
        models.Document.id == doc_id,
        models.Document.user_id == current_user.id
    ).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    doc_tag = db.query(models.DocumentTag).filter(
        models.DocumentTag.document_id == doc_id,
        models.DocumentTag.tag_id == tag_id
    ).first()
    if not doc_tag:
        raise HTTPException(status_code=404, detail="Tag not found on document")
    
    db.delete(doc_tag)
    db.commit()
    
    return _success(message="Tag removed from document")
