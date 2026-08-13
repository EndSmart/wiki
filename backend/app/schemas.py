from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# ============== 通用 ==============
class ResponseBase(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[Any] = None

class PageParams(BaseModel):
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)

class PageData(BaseModel):
    total: int
    items: List[Dict[str, Any]]
    page: int
    page_size: int

# ============== User ==============
class UserBase(BaseModel):
    username: str
    email: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    email: Optional[str] = None

class PasswordChange(BaseModel):
    old_password: str
    new_password: str

class UserResponse(UserBase):
    id: int
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

# ============== Session ==============
class SessionBase(BaseModel):
    title: str
    description: Optional[str] = None

class SessionCreate(SessionBase):
    pass

class SessionUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None

class SessionResponse(SessionBase):
    id: int
    user_id: int
    source_type: str
    status: str
    created_at: datetime
    updated_at: datetime
    document_count: int = 0
    
    class Config:
        from_attributes = True

# ============== Block ==============
class BlockBase(BaseModel):
    block_type: str  # heading, paragraph, code, list, quote, table, image
    content: str
    meta_info: Optional[Dict[str, Any]] = {}
    sort_order: int = 0

class BlockCreate(BlockBase):
    pass

class BlockResponse(BlockBase):
    id: int
    document_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# ============== Document ==============
class DocumentBase(BaseModel):
    title: str
    content: Optional[str] = ""
    content_type: str = "markdown"
    parent_id: Optional[int] = None
    level: int = 0
    sort_order: int = 0
    status: str = "draft"

class DocumentCreate(DocumentBase):
    session_id: int
    blocks: Optional[List[BlockCreate]] = []

class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    content_type: Optional[str] = None
    parent_id: Optional[int] = None
    level: Optional[int] = None
    sort_order: Optional[int] = None
    status: Optional[str] = None

class DocumentResponse(DocumentBase):
    id: int
    session_id: int
    user_id: int
    is_assembled: bool
    assembled_from: Optional[List[int]] = []
    word_count: int
    status: str
    created_at: datetime
    updated_at: datetime
    blocks: List[BlockResponse] = []
    tags: List[Dict[str, Any]] = []
    children_count: int = 0
    
    class Config:
        from_attributes = True

class DocumentAssemble(BaseModel):
    document_ids: List[int]
    title: str
    description: Optional[str] = None

class DocumentExport(BaseModel):
    format: str = "markdown"  # markdown, html, pdf

# ============== Tag ==============
class TagBase(BaseModel):
    name: str
    color: Optional[str] = "#3b82f6"

class TagCreate(TagBase):
    pass

class TagResponse(TagBase):
    id: int
    user_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# ============== Import ==============
class ImportRequest(BaseModel):
    content: Optional[str] = None
    source_type: str = "html"  # html, markdown, text

class ImportResponse(BaseModel):
    session_id: int
    document_id: int
    title: str
    block_count: int

# ============== TTS ==============
class TTSRequest(BaseModel):
    text: str
    voice: Optional[str] = None
    rate: Optional[str] = None

class TTSVoice(BaseModel):
    name: str
    display_name: str
    locale: str
    gender: str

# ============== Search ==============
class SearchRequest(BaseModel):
    query: str
    filters: Optional[Dict[str, Any]] = {}

class SearchResult(BaseModel):
    id: int
    title: str
    content: str
    type: str  # document, session, block
    score: float
    highlight: Optional[str] = None
