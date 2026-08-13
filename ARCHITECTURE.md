# LLM Wiki - 技术架构设计

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                        前端 (Vue 3 + Vite)                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │  Session │ │  文档编辑器 │ │  导入模块  │ │  语音播放  │      │
│  │  管理    │ │  (Markdown)│ │  (HTML/MD)│ │  (TTS)   │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │  文档组装 │ │  全文搜索  │ │  标签管理  │ │  导出模块  │      │
│  │  (拖拽)  │ │  (搜索框)  │ │  (分类)  │ │  MD/PDF  │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │  用户登录 │ │  AI 摘要  │ │  知识图谱  │ │  设置页面  │      │
│  │  (JWT)  │ │(LLM/规则)│ │(ECharts) │ │          │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
└─────────────────────────────────────────────────────────────┘
                              │ HTTP/WebSocket
┌─────────────────────────────────────────────────────────────┐
│                      后端 (FastAPI)                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │  用户认证 │ │  Session │ │  文档管理  │ │  导入服务  │      │
│  │  JWT     │ │  API     │ │  CRUD    │ │  解析器   │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │  语音服务 │ │  文档组装 │ │  全文搜索  │ │  导出服务  │      │
│  │  TTS API │ │  引擎    │ │  SQLite FTS│ │  MD/PDF  │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │  标签管理 │ │  AI 服务  │ │  知识图谱  │ │          │      │
│  │  Tags API│ │  LLM调用 │ │  Graph API│ │          │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                      数据库 (SQLite)                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │  users   │ │ sessions │ │documents │ │  blocks  │      │
│  │ 用户表   │ │ 会话表   │ │ 文档表   │ │ 内容块   │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │document_ │ │  tags    │ │document_ │ │versions  │      │
│  │relations │ │ 标签表   │ │_tags    │ │ 版本表   │      │
│  │ 关系表   │ │          │ │ 关联表   │ │          │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
└─────────────────────────────────────────────────────────────┘
```

## 数据模型设计

### 用户表 (users)
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE,
    password_hash TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 会话表 (sessions)
```sql
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    source_type TEXT DEFAULT 'manual', -- 'manual', 'import_html', 'import_api'
    source_url TEXT,
    status TEXT DEFAULT 'active', -- 'active', 'archived', 'deleted'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### 文档表 (documents)
```sql
CREATE TABLE documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL, -- Markdown 内容
    content_type TEXT DEFAULT 'markdown', -- 'markdown', 'html', 'json'
    parent_id INTEGER, -- 自关联，支持嵌套文档
    level INTEGER DEFAULT 0, -- 文档层级
    sort_order INTEGER DEFAULT 0,
    is_assembled BOOLEAN DEFAULT FALSE, -- 是否为组装文档
    assembled_from TEXT, -- JSON 数组，记录组成文档的 ID 列表
    word_count INTEGER DEFAULT 0,
    status TEXT DEFAULT 'draft', -- 'draft', 'published', 'archived'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES sessions(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (parent_id) REFERENCES documents(id)
);
```

### 内容块表 (blocks)
```sql
CREATE TABLE blocks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL,
    block_type TEXT NOT NULL, -- 'heading', 'paragraph', 'code', 'list', 'quote', 'table', 'image'
    content TEXT NOT NULL,
    metadata TEXT, -- JSON: 语言、标题级别、列表类型等
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE
);
```

### 文档关系表 (document_relations)
```sql
CREATE TABLE document_relations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_document_id INTEGER NOT NULL,
    child_document_id INTEGER NOT NULL,
    relation_type TEXT DEFAULT 'include', -- 'include', 'reference', 'related'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_document_id) REFERENCES documents(id) ON DELETE CASCADE,
    FOREIGN KEY (child_document_id) REFERENCES documents(id) ON DELETE CASCADE,
    UNIQUE(parent_document_id, child_document_id)
);
```

### 标签表 (tags)
```sql
CREATE TABLE tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    color TEXT DEFAULT '#3b82f6',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### 文档标签关联表 (document_tags)
```sql
CREATE TABLE document_tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL,
    tag_id INTEGER NOT NULL,
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE,
    UNIQUE(document_id, tag_id)
);
```

### 版本表 (versions)
```sql
CREATE TABLE versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    change_summary TEXT,
    created_by INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id)
);
```

## 核心 API 设计

### Session 管理
```
POST   /api/sessions              # 创建 session
GET    /api/sessions              # 列表（分页、搜索）
GET    /api/sessions/{id}          # 详情
PUT    /api/sessions/{id}          # 更新
DELETE /api/sessions/{id}          # 删除
POST   /api/sessions/{id}/documents # 从 session 生成文档
```

### 用户认证
```
POST   /api/auth/register          # 用户注册
POST   /api/auth/login             # 用户登录
GET    /api/auth/me                # 当前用户信息
PUT    /api/auth/me                # 更新当前用户信息
POST   /api/auth/me/password       # 修改密码
```

### 文档管理
```
POST   /api/documents              # 创建文档
GET    /api/documents              # 列表（分页、搜索、过滤）
GET    /api/documents/{id}         # 详情（包含 blocks）
PUT    /api/documents/{id}         # 更新
DELETE /api/documents/{id}         # 删除
POST   /api/documents/{id}/assemble # 组装文档（传入子文档 ID 列表）
GET    /api/documents/{id}/export   # 导出（?format=md|pdf|html|json）
POST   /api/documents/{id}/blocks   # 添加内容块
```

### 导入服务
```
POST   /api/import/html            # 导入 HTML 对话文件
POST   /api/import/markdown        # 导入 Markdown
POST   /api/import/text            # 导入纯文本
POST   /api/import/api             # 从 API 导入（配置对接）
```

### 标签管理
```
POST   /api/tags                   # 创建标签
GET    /api/tags                   # 标签列表
GET    /api/tags/{id}              # 标签详情
PUT    /api/tags/{id}              # 更新标签
DELETE /api/tags/{id}              # 删除标签
POST   /api/tags/documents/{doc_id}/tags/{tag_id}  # 为文档添加标签
DELETE /api/tags/documents/{doc_id}/tags/{tag_id}  # 移除文档标签
```

### AI 服务
```
POST   /api/ai/summary             # 文档自动摘要
POST   /api/ai/keywords            # 关键词提取
```

### 知识图谱
```
GET    /api/graph                  # 获取文档/标签关系图数据
```

### 语音服务
```
POST   /api/tts/speak              # 文本转语音（返回音频流）
GET    /api/tts/voices             # 获取可用音色列表
```

### 搜索服务
```
POST   /api/search                 # 全文搜索
```

## 文档组装算法

```python
def assemble_document(document_ids: List[int], title: str) -> Document:
    """
    将多个文档组装成一个新文档
    """
    # 1. 获取所有文档及其 blocks
    # 2. 按层级和排序合并
    # 3. 生成目录（TOC）
    # 4. 处理交叉引用
    # 5. 保存为新文档，记录 assembled_from
    pass
```

## 导入解析器设计

```python
class BaseImporter(ABC):
    @abstractmethod
    def parse(self, content: str) -> List[Block]:
        pass

class HTMLImporter(BaseImporter):
    """解析 HTML 对话导出文件"""
    pass

class MarkdownImporter(BaseImporter):
    """解析 Markdown 文件"""
    pass

class ChatGPTImporter(HTMLImporter):
    """解析 ChatGPT 导出格式"""
    pass

class ClaudeImporter(HTMLImporter):
    """解析 Claude 导出格式"""
    pass
```

## 前端路由设计

```
/                    # 首页 - Dashboard
/login               # 登录/注册
/sessions            # Session 列表
/sessions/:id        # Session 详情
/documents           # 文档列表
/documents/:id       # 文档编辑器
/assemble            # 文档组装页面
/import              # 导入页面
/search              # 全文搜索
/tags                # 标签管理
/graph               # 知识图谱可视化
/settings            # 设置
```

## 扩展功能规划

### Phase 1 (核心功能)
- [x] Session 管理
- [x] 文档自动生成
- [x] 基础文档编辑
- [x] 数据库存储

### Phase 2 (导入导出)
- [x] HTML 导入
- [x] Markdown 导入/导出
- [x] 文档组装

### Phase 3 (语音与搜索)
- [x] 语音朗读
- [x] 全文搜索
- [x] 标签系统

### Phase 4 (高级功能)
- [x] 用户认证（JWT）
- [x] PDF 导出
- [x] AI 辅助整理（自动摘要、关键词）
- [x] 知识图谱可视化
- [ ] 协作与分享
- [ ] 版本对比
