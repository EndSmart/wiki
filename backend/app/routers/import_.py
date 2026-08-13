from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app import models
from app.auth import get_current_user
from app.services.import_service import ImportService

router = APIRouter(prefix="/import", tags=["import"])
import_service = ImportService()

async def _process_import(
    content: str,
    session_title: str,
    source_type: str,
    current_user: models.User,
    db: Session
):
    """通用导入处理"""
    if source_type == "html":
        blocks = import_service.parse_html(content)
        doc_content = import_service.blocks_to_markdown(blocks)
    elif source_type == "markdown":
        blocks = import_service.parse_markdown(content)
        doc_content = content
    else:
        blocks = import_service.parse_text(content)
        doc_content = content
    
    session = models.Session(
        user_id=current_user.id,
        title=session_title,
        source_type=f"import_{source_type}",
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    
    doc = models.Document(
        session_id=session.id,
        user_id=current_user.id,
        title=session_title,
        content=doc_content,
        word_count=len(doc_content),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    
    for i, block_data in enumerate(blocks):
        block = models.Block(
            document_id=doc.id,
            block_type=block_data["block_type"],
            content=block_data["content"],
            meta_info=block_data.get("meta_info", {}),
            sort_order=i,
        )
        db.add(block)
    db.commit()
    
    return {
        "code": 200,
        "data": {
            "session_id": session.id,
            "document_id": doc.id,
            "title": doc.title,
            "block_count": len(blocks),
        }
    }

@router.post("/html")
async def import_html(
    file: Optional[UploadFile] = File(None),
    content: Optional[str] = Form(None),
    session_title: Optional[str] = Form("Imported Session"),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """导入 HTML 文件"""
    if file:
        content = (await file.read()).decode("utf-8")
    elif not content:
        raise HTTPException(status_code=400, detail="No content provided")
    
    return await _process_import(content, session_title, "html", current_user, db)

@router.post("/markdown")
async def import_markdown(
    file: Optional[UploadFile] = File(None),
    content: Optional[str] = Form(None),
    session_title: Optional[str] = Form("Imported Markdown"),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """导入 Markdown 文件"""
    if file:
        content = (await file.read()).decode("utf-8")
    elif not content:
        raise HTTPException(status_code=400, detail="No content provided")
    
    return await _process_import(content, session_title, "markdown", current_user, db)

@router.post("/text")
async def import_text(
    content: str = Form(...),
    session_title: Optional[str] = Form("Imported Text"),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """导入纯文本"""
    return await _process_import(content, session_title, "text", current_user, db)
