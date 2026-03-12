"""
FastAPI客户端

用于Streamlit前端调用FastAPI后端
"""
import requests
from typing import Optional, Dict, Any
import asyncio
import websockets
import json
from config.settings import get_settings

settings = get_settings()


class APIClient:
    """FastAPI客户端"""

    def __init__(self, base_url: str = None):
        self.base_url = base_url or f"http://{settings.app_host}:{settings.app_port}"

    def chat(self, query: str, session_id: str = "default") -> Dict[str, Any]:
        """
        聊天接口（REST）

        Args:
            query: 用户查询
            session_id: 会话ID

        Returns:
            响应数据
        """
        url = f"{self.base_url}/api/chat"
        response = requests.post(url, json={
            "query": query,
            "session_id": session_id
        })
        response.raise_for_status()
        return response.json()

    async def chat_stream(self, query: str, session_id: str = "default"):
        """
        聊天接口（WebSocket流式）

        Args:
            query: 用户查询
            session_id: 会话ID

        Yields:
            流式响应数据
        """
        url = f"ws://{settings.app_host}:{settings.app_port}/api/chat/stream"

        async with websockets.connect(url) as websocket:
            # 发送查询
            await websocket.send_json({
                "query": query,
                "session_id": session_id
            })

            # 接收响应
            async for message in websocket:
                data = json.loads(message)
                yield data

    def get_documents_status(self) -> Dict[str, Any]:
        """
        获取文档状态

        Returns:
            文档状态数据
        """
        url = f"{self.base_url}/api/documents/status"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()

    def reload_documents(self, force: bool = False) -> Dict[str, Any]:
        """
        重新加载文档

        Args:
            force: 是否强制重建索引

        Returns:
            重新加载结果
        """
        url = f"{self.base_url}/api/documents/reload"
        response = requests.post(url, json={"force": force})
        response.raise_for_status()
        return response.json()

    def health_check(self) -> Dict[str, Any]:
        """
        健康检查

        Returns:
            健康状态数据
        """
        url = f"{self.base_url}/health"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()


# 全局客户端实例
_api_client: Optional[APIClient] = None


def get_api_client() -> APIClient:
    """
    获取API客户端单例

    Returns:
        APIClient实例
    """
    global _api_client
    if _api_client is None:
        _api_client = APIClient()
    return _api_client
