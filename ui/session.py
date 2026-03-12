"""
会话状态管理

管理 Streamlit 的会话状态
"""
import streamlit as st
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime

from agents.langchain_integration import create_agent_chain
from memory.conversation_memory import get_conversation_memory


def init_session_state():
    """初始化会话状态"""
    # 初始化配置
    if "config" not in st.session_state:
        st.session_state.config = {
            "app_title": "保险智能问答助手",
            "app_version": "1.0.0",
            "model_name": "qwen-plus"
        }

    # 初始化当前会话 ID
    if "current_session_id" not in st.session_state:
        st.session_state.current_session_id = "default"

    # 初始化所有会话列表
    if "sessions" not in st.session_state:
        st.session_state.sessions = {
            "default": {
                "name": "默认对话",
                "created_at": datetime.now().isoformat(),
                "messages": []
            }
        }

    # 初始化 Agent 链（延迟初始化）
    if "agent_chain" not in st.session_state:
        st.session_state.agent_chain = None

    # 初始化处理状态
    if "processing" not in st.session_state:
        st.session_state.processing = False

    # 初始化停止请求标志
    if "stop_requested" not in st.session_state:
        st.session_state.stop_requested = False


def get_agent_chain():
    """获取 Agent 链（懒加载）"""
    if st.session_state.agent_chain is None:
        st.session_state.agent_chain = create_agent_chain()
        st.session_state.agent_ready = True
    return st.session_state.agent_chain


def get_current_session_id() -> str:
    """获取当前会话 ID"""
    return st.session_state.current_session_id


def set_current_session_id(session_id: str):
    """设置当前会话 ID"""
    if session_id in st.session_state.sessions:
        st.session_state.current_session_id = session_id


def create_new_session(name: str = None) -> str:
    """创建新会话"""
    import uuid
    session_id = str(uuid.uuid4())[:8]

    if name is None:
        count = len(st.session_state.sessions)
        name = f"对话 {count + 1}"

    st.session_state.sessions[session_id] = {
        "name": name,
        "created_at": datetime.now().isoformat(),
        "messages": []
    }

    return session_id


def delete_session(session_id: str):
    """删除会话"""
    if session_id in st.session_state.sessions:
        del st.session_state.sessions[session_id]

        # 重置对话记忆
        memory = get_conversation_memory(session_id)
        memory.clear()

        # 如果删除的是当前会话，切换到默认会话
        if st.session_state.current_session_id == session_id:
            st.session_state.current_session_id = "default"


def rename_session(session_id: str, new_name: str):
    """重命名会话"""
    if session_id in st.session_state.sessions:
        st.session_state.sessions[session_id]["name"] = new_name


def get_all_sessions() -> Dict[str, Dict[str, Any]]:
    """获取所有会话"""
    return st.session_state.sessions


def add_message_to_session(session_id: str, role: str, content: str):
    """添加消息到会话"""
    if session_id in st.session_state.sessions:
        message = {
            "role": role,  # "user" or "assistant"
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        st.session_state.sessions[session_id]["messages"].append(message)


def get_session_messages(session_id: str) -> List[Dict[str, Any]]:
    """获取会话消息"""
    if session_id in st.session_state.sessions:
        return st.session_state.sessions[session_id]["messages"]
    return []


def reset_session(session_id: str = None):
    """重置会话"""
    if session_id is None:
        session_id = st.session_state.current_session_id

    # 清空对话记忆
    memory = get_conversation_memory(session_id)
    memory.clear()

    # 清空消息
    if session_id in st.session_state.sessions:
        st.session_state.sessions[session_id]["messages"] = []

    st.rerun()


def export_session(session_id: str = None) -> str:
    """导出会话为 Markdown"""
    if session_id is None:
        session_id = st.session_state.current_session_id

    messages = get_session_messages(session_id)
    session_info = st.session_state.sessions.get(session_id, {})
    session_name = session_info.get("name", "对话")

    # 生成 Markdown
    lines = []
    lines.append(f"# {session_name}\n")
    lines.append(f"**创建时间**: {session_info.get('created_at', '')}\n")
    lines.append(f"**导出时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    lines.append("---\n")

    for msg in messages:
        if msg["role"] == "user":
            lines.append(f"## 👤 用户\n")
        else:
            lines.append(f"## 🤖 助手\n")
        lines.append(f"{msg['content']}\n")

    return "\n".join(lines)
