"""
Pydantic数据模型

定义API的请求和响应模型
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Literal
from datetime import datetime


class ChatMessage(BaseModel):
    """聊天消息"""
    role: Literal["user", "assistant"]
    content: str
    timestamp: Optional[str] = None


class ChatRequest(BaseModel):
    """聊天请求"""
    query: str = Field(..., description="用户查询")
    session_id: str = Field(default="default", description="会话ID")


class ChatResponse(BaseModel):
    """聊天响应"""
    response: str
    processing_mode: Literal["reactive", "deliberative"]
    doc_sources: List[str]
    session_id: str
    timestamp: str
    metadata: Optional[Dict[str, Any]] = None


class ReloadDocumentsRequest(BaseModel):
    """重新加载文档请求"""
    force: bool = Field(default=False, description="是否强制重建索引")


class ReloadDocumentsResponse(BaseModel):
    """重新加载文档响应"""
    status: str
    files_processed: int
    errors: List[str]


class DocumentStatus(BaseModel):
    """文档状态"""
    name: str
    hash: str
    chunks: int
    last_updated: str


class DocumentsStatusResponse(BaseModel):
    """文档状态响应"""
    total_docs: int
    last_updated: str
    files: List[DocumentStatus]


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    version: str
    services: Dict[str, bool]
