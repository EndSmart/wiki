# LLM Wiki

> 灵感来自 Andrej Karpathy 的理念：将大语言模型视为一个可交互的知识库，每次对话都是构建结构化知识的过程。

## 核心理念

- **对话即文档**：与大模型的每次对话（session）自动生成结构化的 wiki 文档
- **知识可组装**：多个文档可以组合、嵌套，形成更大的知识体系
- **多源导入**：支持从各种来源（HTML、Markdown、API 等）导入对话内容
- **可听可读**：支持语音朗读，让知识获取更自然

## 技术栈

- **前端**：Vue 3 + TypeScript + Vite
- **后端**：Python + FastAPI
- **数据库**：SQLite（开发）/ PostgreSQL（生产）
- **语音**：Web Speech API（前端）+ Edge-TTS（后端备选）

## 功能模块

### 1. Session 文档化
- 自动将对话历史转为结构化 Markdown/JSON
- 支持标题层级、代码块、关键信息提取
- 可手动编辑和补充

### 2. 文档组装
- 多文档拖拽组合
- 支持嵌套结构（文档包含子文档）
- 自动生成目录和索引

### 3. 多源导入
- 前端上传：HTML 对话导出文件、Markdown、纯文本
- 服务端导入：API 对接、文件监控、数据库同步
- 支持 ChatGPT、Claude、Kimi 等主流平台的导出格式

### 4. 存储与导出
- 服务端持久化存储
- Web 端导出为 Markdown、PDF、HTML
- 版本历史管理

### 5. 语音朗读
- 前端 Web Speech API 朗读
- 服务端 TTS 生成音频文件
- 支持语速、音色调节

### 6. 数据库设计
- 用户管理
- Session / Document / Block 三级存储
- 版本控制与变更历史

## 扩展功能

- [x] **用户认证**：JWT 登录/注册，前端路由守卫
- [x] **全文搜索**：基于文档内容的快速检索
- [x] **标签系统**：多维度分类管理，文档-标签关联
- [x] **PDF 导出**：后端生成 PDF，前端一键下载
- [x] **AI 辅助整理**：自动摘要、关键词提取（支持配置 LLM API，未配置时使用本地规则模式）
- [x] **知识图谱**：文档、标签、Session 关系可视化（ECharts 力导向图）
- [ ] **分享协作**：链接分享、权限控制
- [ ] **版本对比**：可视化版本差异

## 快速开始

```bash
# 1. 进入项目目录
cd wiki

# 2. 启动后端
cd backend
pip install -r requirements.txt
# 可选：配置环境变量
cp .env.example .env
python -m uvicorn app.main:app --reload

# 3. 启动前端（新终端）
cd ../frontend/llm-wiki
npm install
npm run dev
```

前端默认访问 http://localhost:5173，后端 API 默认 http://localhost:8000。

## 环境变量

后端的 `.env` 示例：

```bash
SECRET_KEY=your-secret-key
LLM_API_KEY=your-llm-api-key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-3.5-turbo
```
