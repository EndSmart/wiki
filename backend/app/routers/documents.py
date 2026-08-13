from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional

from app.database import get_db
from app import models, schemas
from app.auth import get_current_user
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["documents"])

document_service = DocumentService()

def check_document_owner(doc_id: int, user_id: int, db: Session):
    doc = db.query(models.Document).filter(
        models.Document.id == doc_id,
        models.Document.user_id == user_id
    ).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

def _success(data=None, message="success"):
    return {"code": 200, "message": message, "data": data}

@router.post("")
def create_document(
    doc: schemas.DocumentCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建文档"""
    # 检查 session 是否属于当前用户
    session = db.query(models.Session).filter(
        models.Session.id == doc.session_id,
        models.Session.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    db_doc = models.Document(
        session_id=doc.session_id,
        user_id=current_user.id,
        title=doc.title,
        content=doc.content,
        content_type=doc.content_type,
        parent_id=doc.parent_id,
        level=doc.level,
        sort_order=doc.sort_order,
        status=doc.status,
        word_count=len(doc.content or ""),
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    
    if doc.blocks:
        for i, block_data in enumerate(doc.blocks):
            block = models.Block(
                document_id=db_doc.id,
                block_type=block_data.block_type,
                content=block_data.content,
                meta_info=block_data.meta_info or {},
                sort_order=block_data.sort_order or i,
            )
            db.add(block)
        db.commit()
    
    db.refresh(db_doc)
    return _success(db_doc)

@router.get("")
def list_documents(
    session_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    parent_id: Optional[int] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取当前用户的文档列表"""
    query = db.query(models.Document).filter(models.Document.user_id == current_user.id)
    
    if session_id:
        query = query.filter(models.Document.session_id == session_id)
    if status:
        query = query.filter(models.Document.status == status)
    if parent_id is not None:
        query = query.filter(models.Document.parent_id == parent_id)
    
    total = query.count()
    docs = query.order_by(models.Document.sort_order, models.Document.created_at.desc()) \
                .offset((page - 1) * page_size).limit(page_size).all()
    
    items = []
    for doc in docs:
        items.append({
            "id": doc.id,
            "title": doc.title,
            "content": doc.content,
            "content_type": doc.content_type,
            "session_id": doc.session_id,
            "user_id": doc.user_id,
            "parent_id": doc.parent_id,
            "level": doc.level,
            "sort_order": doc.sort_order,
            "is_assembled": doc.is_assembled,
            "assembled_from": doc.assembled_from,
            "word_count": doc.word_count,
            "status": doc.status,
            "created_at": doc.created_at.isoformat() if doc.created_at else None,
            "updated_at": doc.updated_at.isoformat() if doc.updated_at else None,
        })
    
    return _success({
        "total": total,
        "items": items,
        "page": page,
        "page_size": page_size,
    })

@router.get("/{doc_id}")
def get_document(
    doc_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取文档详情"""
    doc = db.query(models.Document).options(
        joinedload(models.Document.blocks),
        joinedload(models.Document.tags)
    ).filter(
        models.Document.id == doc_id,
        models.Document.user_id == current_user.id
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # 手动序列化，避免 Pydantic 无法处理 ORM 对象
    data = {
        "id": doc.id,
        "title": doc.title,
        "content": doc.content,
        "content_type": doc.content_type,
        "session_id": doc.session_id,
        "user_id": doc.user_id,
        "parent_id": doc.parent_id,
        "level": doc.level,
        "sort_order": doc.sort_order,
        "is_assembled": doc.is_assembled,
        "assembled_from": doc.assembled_from or [],
        "word_count": doc.word_count,
        "status": doc.status,
        "created_at": doc.created_at.isoformat() if doc.created_at else None,
        "updated_at": doc.updated_at.isoformat() if doc.updated_at else None,
        "blocks": [
            {
                "id": b.id,
                "document_id": b.document_id,
                "block_type": b.block_type,
                "content": b.content,
                "meta_info": b.meta_info or {},
                "sort_order": b.sort_order,
                "created_at": b.created_at.isoformat() if b.created_at else None,
            }
            for b in doc.blocks
        ],
        "tags": [
            {
                "id": t.id,
                "user_id": t.user_id,
                "name": t.name,
                "color": t.color,
                "created_at": t.created_at.isoformat() if t.created_at else None,
            }
            for t in doc.tags
        ],
        "children_count": len(doc.children) if hasattr(doc, 'children') else 0,
    }
    return _success(data)

@router.put("/{doc_id}")
def update_document(
    doc_id: int,
    update: schemas.DocumentUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新文档"""
    doc = check_document_owner(doc_id, current_user.id, db)
    
    # 保存版本历史
    version = models.Version(
        document_id=doc.id,
        content=doc.content,
        change_summary="Document updated",
        created_by=current_user.id,
    )
    db.add(version)
    
    update_data = update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(doc, field, value)
    
    if "content" in update_data:
        doc.word_count = len(update_data["content"])
    
    db.commit()
    db.refresh(doc)
    return _success(doc)

@router.delete("/{doc_id}", response_model=schemas.ResponseBase)
def delete_document(
    doc_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除文档"""
    doc = check_document_owner(doc_id, current_user.id, db)
    
    db.delete(doc)
    db.commit()
    return _success(message="Document deleted")

@router.post("/{doc_id}/assemble")
def assemble_document(
    doc_id: int,
    req: schemas.DocumentAssemble,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """组装文档 - 将多个文档合并为一个"""
    parent_doc = check_document_owner(doc_id, current_user.id, db)
    
    # 获取所有子文档（必须属于当前用户）
    child_docs = db.query(models.Document).filter(
        models.Document.id.in_(req.document_ids),
        models.Document.user_id == current_user.id
    ).order_by(models.Document.sort_order).all()
    
    if len(child_docs) != len(req.document_ids):
        raise HTTPException(status_code=404, detail="Some documents not found")
    
    assembled_content = document_service.assemble_documents(child_docs, req.title)
    
    parent_doc.content = assembled_content
    parent_doc.is_assembled = True
    parent_doc.assembled_from = req.document_ids
    parent_doc.word_count = len(assembled_content)
    
    db.query(models.Block).filter(models.Block.document_id == doc_id).delete()
    
    blocks = document_service.parse_markdown_to_blocks(assembled_content)
    for i, block_data in enumerate(blocks):
        block = models.Block(
            document_id=doc_id,
            block_type=block_data["block_type"],
            content=block_data["content"],
            meta_info=block_data.get("meta_info", {}),
            sort_order=i,
        )
        db.add(block)
    
    db.commit()
    db.refresh(parent_doc)
    return _success(parent_doc)

@router.get("/{doc_id}/export")
def export_document(
    doc_id: int,
    format: str = "markdown",
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """导出文档"""
    doc = check_document_owner(doc_id, current_user.id, db)
    
    if format == "markdown":
        return {
            "code": 200,
            "data": {
                "filename": f"{doc.title}.md",
                "content": doc.content,
                "content_type": "text/markdown",
            }
        }
    elif format == "html":
        html_content = document_service.markdown_to_html(doc.content)
        return {
            "code": 200,
            "data": {
                "filename": f"{doc.title}.html",
                "content": html_content,
                "content_type": "text/html",
            }
        }
    elif format == "json":
        return {
            "code": 200,
            "data": {
                "filename": f"{doc.title}.json",
                "content": {
                    "title": doc.title,
                    "content": doc.content,
                    "blocks": [{"type": b.block_type, "content": b.content} for b in doc.blocks],
                },
                "content_type": "application/json",
            }
        }
    elif format == "pdf":
        pdf_bytes = document_service.markdown_to_pdf(doc.title, doc.content)
        if isinstance(pdf_bytes, bytearray):
            pdf_bytes = bytes(pdf_bytes)
        from fastapi.responses import Response
        from urllib.parse import quote
        safe_filename = quote(f"{doc.title}.pdf")
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{safe_filename}",
            }
        )
    else:
        raise HTTPException(status_code=400, detail="Unsupported format")

@router.post("/{doc_id}/blocks")
def add_block(
    doc_id: int,
    block: schemas.BlockCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """向文档添加 block"""
    doc = check_document_owner(doc_id, current_user.id, db)
    
    db_block = models.Block(
        document_id=doc_id,
        block_type=block.block_type,
        content=block.content,
        meta_info=block.meta_info or {},
        sort_order=block.sort_order,
    )
    db.add(db_block)
    db.commit()
    db.refresh(db_block)
    return _success(db_block)
