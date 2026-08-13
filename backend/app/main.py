from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import sessions, documents, import_, tts, search, auth, tags, ai, graph
import os

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LLM Wiki API",
    description="LLM Wiki 后端 API",
    version="1.0.0",
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],  # 前端地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix="/api")
app.include_router(sessions.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(import_.router, prefix="/api")
app.include_router(tts.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(tags.router, prefix="/api")
app.include_router(ai.router, prefix="/api")
app.include_router(graph.router, prefix="/api")

@app.get("/")
def root():
    return {"message": "LLM Wiki API", "version": "1.0.0"}

@app.get("/api/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
