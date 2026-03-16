"""
FastAPI主应用
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from api.routes.chat import router as chat_router
from api.routes.documents import router as documents_router
from config.settings import get_settings

settings = get_settings()

# 创建FastAPI应用
app = FastAPI(
    title="保险智能问答助手API",
    description="基于LangGraph和LlamaIndex的智能问答系统",
    version="3.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(chat_router, prefix="/api", tags=["chat"])
app.include_router(documents_router, prefix="/api/documents", tags=["documents"])

# 健康检查端点
@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "version": "3.0.0",
        "services": {
            "elasticsearch": True,  # TODO: 实际检查ES连接
            "llm": True,  # TODO: 实际检查LLM可用性
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug
    )
