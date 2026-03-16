"""
聊天API路由
"""
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import Optional, List
import json
from datetime import datetime

from agents.graph import create_insurance_qa_workflow
from memory.conversation_memory import get_conversation_memory

router = APIRouter()

# 请求模型
class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = "default"

# 响应模型
class ChatResponse(BaseModel):
    response: str
    processing_mode: str
    doc_sources: List[str]
    session_id: str
    timestamp: str

# POST /api/chat - REST接口
@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """聊天接口（REST）"""
    try:
        # 获取对话历史
        memory = get_conversation_memory(request.session_id)
        history = memory.get_all_turns()

        # 准备初始状态
        initial_state = {
            "user_query": request.query,
            "session_id": request.session_id,
            "conversation_history": [
                {"role": "user", "content": turn.user_input}
                for turn in history
            ],
            "query_type": None,
            "processing_mode": None,
            "retrieved_docs": [],
            "doc_sources": [],
            "response": None,
            "processing_metadata": {},
            "current_turn": len(history) + 1,
            "current_phase": None,
            "error": None
        }

        # 运行工作流
        workflow = create_insurance_qa_workflow()
        result = workflow.invoke(initial_state)

        # 保存对话
        memory.add_turn(
            user_input=request.query,
            assistant_response=result["response"]
        )

        return ChatResponse(
            response=result["response"],
            processing_mode=result.get("processing_mode", "unknown"),
            doc_sources=result.get("doc_sources", []),
            session_id=request.session_id,
            timestamp=datetime.now().isoformat()
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# WebSocket /api/chat/stream - 流式接口
@router.websocket("/chat/stream")
async def chat_stream(websocket: WebSocket):
    """聊天接口（WebSocket流式）"""
    await websocket.accept()

    try:
        # 接收初始消息
        data = await websocket.receive_json()
        query = data.get("query")
        session_id = data.get("session_id", "default")

        # 发送处理状态
        await websocket.send_json({
            "type": "thinking",
            "content": "正在评估查询类型..."
        })

        # 获取对话历史
        memory = get_conversation_memory(session_id)
        history = memory.get_all_turns()

        # 准备初始状态
        initial_state = {
            "user_query": query,
            "session_id": session_id,
            "conversation_history": [
                {"role": "user", "content": turn.user_input}
                for turn in history
            ],
            "query_type": None,
            "processing_mode": None,
            "retrieved_docs": [],
            "doc_sources": [],
            "response": None,
            "processing_metadata": {},
            "current_turn": len(history) + 1,
            "current_phase": None,
            "error": None
        }

        # 创建工作流
        workflow = create_insurance_qa_workflow()

        # 逐步处理并发送状态更新
        await websocket.send_json({
            "type": "analyzing",
            "content": "正在检索相关文档...",
            "data": {"phase": "retrieval"}
        })

        result = workflow.invoke(initial_state)

        await websocket.send_json({
            "type": "responding",
            "content": "正在生成回复...",
            "data": {
                "processing_mode": result.get("processing_mode"),
                "doc_sources": result.get("doc_sources", [])
            }
        })

        # 发送最终响应
        await websocket.send_json({
            "type": "done",
            "content": result["response"],
            "data": {
                "processing_mode": result.get("processing_mode"),
                "doc_sources": result.get("doc_sources", []),
                "session_id": session_id,
                "timestamp": datetime.now().isoformat()
            }
        })

        # 保存对话
        memory.add_turn(
            user_input=query,
            assistant_response=result["response"]
        )

    except WebSocketDisconnect:
        print("WebSocket连接断开")
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "content": str(e)
        })
