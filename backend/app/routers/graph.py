from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.auth import get_current_user

router = APIRouter(prefix="/graph", tags=["graph"])

@router.get("")
def get_knowledge_graph(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取知识图谱数据"""
    # 获取用户的所有文档
    documents = db.query(models.Document).filter(
        models.Document.user_id == current_user.id
    ).all()
    
    # 获取所有标签
    tags = db.query(models.Tag).filter(
        models.Tag.user_id == current_user.id
    ).all()
    
    # 获取文档关系
    relations = db.query(models.DocumentRelation).filter(
        models.DocumentRelation.parent_document_id.in_([d.id for d in documents]),
        models.DocumentRelation.child_document_id.in_([d.id for d in documents])
    ).all()
    
    # 构建节点
    nodes = []
    doc_nodes = {}
    
    for doc in documents:
        node = {
            "id": f"doc_{doc.id}",
            "name": doc.title,
            "type": "document",
            "category": 0,
            "value": doc.word_count or 1,
            "symbolSize": max(20, min(60, 20 + (doc.word_count or 0) / 50)),
            "data": {
                "id": doc.id,
                "title": doc.title,
                "is_assembled": doc.is_assembled,
                "status": doc.status,
            }
        }
        nodes.append(node)
        doc_nodes[doc.id] = node
    
    # 为标签创建节点
    tag_nodes = {}
    for tag in tags:
        node = {
            "id": f"tag_{tag.id}",
            "name": tag.name,
            "type": "tag",
            "category": 1,
            "value": 1,
            "symbolSize": 25,
            "itemStyle": {"color": tag.color},
            "data": {"id": tag.id, "name": tag.name, "color": tag.color}
        }
        nodes.append(node)
        tag_nodes[tag.id] = node
    
    # 构建边
    links = []
    
    # 1. 同一 Session 的文档连接
    session_docs = {}
    for doc in documents:
        if doc.session_id not in session_docs:
            session_docs[doc.session_id] = []
        session_docs[doc.session_id].append(doc.id)
    
    for session_id, doc_ids in session_docs.items():
        for i in range(len(doc_ids)):
            for j in range(i + 1, len(doc_ids)):
                links.append({
                    "source": f"doc_{doc_ids[i]}",
                    "target": f"doc_{doc_ids[j]}",
                    "relation": "same_session",
                    "value": 1,
                })
    
    # 2. 组装关系
    for doc in documents:
        if doc.is_assembled and doc.assembled_from:
            for child_id in doc.assembled_from:
                links.append({
                    "source": f"doc_{doc.id}",
                    "target": f"doc_{child_id}",
                    "relation": "assembled_from",
                    "value": 3,
                })
    
    # 3. 显式的文档关系
    for rel in relations:
        links.append({
            "source": f"doc_{rel.parent_document_id}",
            "target": f"doc_{rel.child_document_id}",
            "relation": rel.relation_type,
            "value": 2,
        })
    
    # 4. 文档-标签关系
    for doc in documents:
        for tag in doc.tags:
            links.append({
                "source": f"doc_{doc.id}",
                "target": f"tag_{tag.id}",
                "relation": "has_tag",
                "value": 1,
            })
    
    return {
        "code": 200,
        "data": {
            "nodes": nodes,
            "links": links,
            "categories": [
                {"name": "文档"},
                {"name": "标签"},
            ]
        }
    }
