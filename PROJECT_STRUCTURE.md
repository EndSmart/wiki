LLM-Wiki/
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI 入口与路由注册
│   │   ├── config.py            # Pydantic 配置管理（JWT、TTS、LLM）
│   │   ├── database.py          # SQLite 数据库连接与依赖
│   │   ├── auth.py              # JWT 认证、密码哈希、当前用户依赖
│   │   ├── models.py            # SQLAlchemy 数据模型
│   │   ├── schemas.py           # Pydantic 请求/响应模型
│   │   ├── routers/             # API 路由
│   │   │   ├── __init__.py
│   │   │   ├── auth.py          # 用户注册/登录/信息
│   │   │   ├── sessions.py      # Session 管理
│   │   │   ├── documents.py     # 文档 CRUD、组装、导出
│   │   │   ├── import_.py       # HTML/Markdown/文本导入
│   │   │   ├── tts.py           # 语音合成
│   │   │   ├── search.py        # 全文搜索
│   │   │   ├── tags.py          # 标签与文档标签关联
│   │   │   ├── ai.py            # AI 摘要/关键词
│   │   │   └── graph.py         # 知识图谱数据
│   │   └── services/            # 业务逻辑
│   │       ├── __init__.py
│   │       ├── document_service.py  # 文档解析、组装、PDF/HTML 导出
│   │       ├── import_service.py    # 导入解析
│   │       └── llm_service.py       # LLM 调用与降级规则摘要
│   ├── alembic/                 # 数据库迁移
│   ├── data/                    # SQLite 数据文件
│   ├── tests/                   # 测试目录
│   ├── requirements.txt
│   ├── .env.example             # 环境变量示例
│   └── Dockerfile
├── frontend/llm-wiki/           # Vue 3 + TypeScript + Vite 前端
│   ├── src/
│   │   ├── main.ts              # 入口
│   │   ├── App.vue              # 侧边栏导航与布局
│   │   ├── router/              # Vue Router
│   │   │   └── index.ts
│   │   ├── stores/              # Pinia 状态管理
│   │   │   ├── auth.ts          # 用户认证状态
│   │   │   ├── session.ts
│   │   │   ├── document.ts
│   │   │   ├── tag.ts
│   │   │   └── counter.ts
│   │   ├── api/                 # API 客户端与接口封装
│   │   │   ├── client.ts        # axios 实例与拦截器
│   │   │   ├── auth.ts
│   │   │   ├── sessions.ts
│   │   │   ├── documents.ts
│   │   │   ├── import.ts
│   │   │   ├── tts.ts
│   │   │   ├── search.ts
│   │   │   ├── tags.ts
│   │   │   ├── ai.ts
│   │   │   └── graph.ts
│   │   ├── views/               # 页面视图
│   │   │   ├── HomeView.vue
│   │   │   ├── LoginView.vue
│   │   │   ├── SessionsView.vue
│   │   │   ├── SessionDetail.vue
│   │   │   ├── DocumentsView.vue
│   │   │   ├── DocumentEditor.vue
│   │   │   ├── AssembleView.vue
│   │   │   ├── ImportView.vue
│   │   │   ├── SearchView.vue
│   │   │   ├── TagsView.vue
│   │   │   ├── GraphView.vue
│   │   │   └── AboutView.vue
│   │   ├── components/          # 通用组件
│   │   ├── assets/              # 样式与静态资源
│   │   └── types/               # TypeScript 类型
│   ├── dist/                    # 构建产物
│   ├── public/
│   ├── index.html
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── package.json
│   └── Dockerfile
├── docs/                        # 文档
│   ├── README.md
│   └── ARCHITECTURE.md
├── README.md
├── ARCHITECTURE.md
├── PROJECT_STRUCTURE.md
└── docker-compose.yml
