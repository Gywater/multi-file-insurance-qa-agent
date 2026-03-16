"""
聊天界面组件

提供主要的聊天交互界面（支持API调用）
"""
import streamlit as st
from typing import Dict, Any

from ui.session import (
    get_current_session_id,
    add_message_to_session,
    get_session_messages
)
from frontend.api_client import get_api_client


def render_chat():
    """渲染聊天界面"""
    from utils.logger import log
    import time

    st.title("💬 保险智能问答")

    # 获取当前会话ID
    session_id = get_current_session_id()

    # 获取会话历史
    messages = get_session_messages(session_id)

    # 渲染历史消息
    for message in messages:
        render_message(message)

    # === 处理状态管理（方案C：简化版）===
    # 获取状态变量
    is_processing = st.session_state.get("processing", False)
    processing_id = st.session_state.get("processing_id", None)
    pending_query = st.session_state.get("pending_query", None)
    processing_query = st.session_state.get("processing_query", None)

    # 显示处理状态
    if is_processing and pending_query:
        query_preview = pending_query[:30] + "..." if len(pending_query) > 30 else pending_query
        st.markdown(f"🔄 正在思考中...\n\n**问题**: {query_preview}")
        log(f"[UI] 正在处理中 (ID: {processing_id}): {query_preview}")
    elif is_processing:
        st.markdown("🔄 正在思考中...")
        log(f"[UI] 正在处理中 (ID: {processing_id})")
    else:
        if pending_query is None:
            log(f"[UI] 无 pending_query，等待用户输入")

    # === 核心处理逻辑：方案C（简化版）===
    if pending_query and is_processing:
        # 检查：查询是否匹配
        if pending_query != processing_query:
            log(f"[UI] ⚠️ 查询不匹配，清除 pending_query")
            log(f"[UI] pending_query: {repr(pending_query)}")
            log(f"[UI] processing_query: {repr(processing_query)}")
            st.session_state.pending_query = None
            st.rerun()
            return

        # 开始处理查询
        log(f"[处理] 🔒 开始处理查询: {pending_query} (ID: {processing_id})")

        try:
            # 调用FastAPI后端
            log(f"[处理] 准备调用FastAPI后端")
            api_client = get_api_client()
            log(f"[处理] API客户端获取成功")

            # 调用API处理查询
            log(f"[处理] 调用API处理查询")
            api_response = api_client.chat(pending_query, session_id)
            log(f"[处理] API查询处理完成")

            # 提取响应和元数据
            response = api_response.get("response", "")
            metadata = api_response.get("metadata", {})
            processing_mode = api_response.get("processing_mode", "unknown")
            doc_sources = api_response.get("doc_sources", [])
            query_type = api_response.get("query_type", "")
            current_phase = api_response.get("current_phase", "")

            log(f"[处理] 响应长度: {len(response)} 字符")
            log(f"[处理] 处理模式: {processing_mode}")
            log(f"[处理] 查询类型: {query_type}")

            # 添加助手响应到会话（带完整元数据）
            log(f"[处理] 准备添加助手回答到会话...")
            add_message_to_session(
                session_id,
                "assistant",
                response,
                processing_metadata=metadata,
                processing_mode=processing_mode,
                doc_sources=doc_sources,
                query_type=query_type,
                current_phase=current_phase
            )
            log(f"[处理] 已成功添加助手回答到会话")

        except Exception as e:
            # 错误处理
            log(f"[处理] ❌ 处理失败: {e}")
            import traceback
            traceback.print_exc()

            error_msg = str(e)
            if "timeout" in error_msg.lower() or "timed out" in error_msg.lower():
                error_message = "抱歉，请求超时。请检查网络连接或稍后重试。"
            elif "connection" in error_msg.lower() or "network" in error_msg.lower():
                error_message = "抱歉，网络连接出现问题，请检查网络后重试。"
            elif "api" in error_msg.lower() or "key" in error_msg.lower():
                error_message = "抱歉，API配置出现问题，请检查API密钥。"
            else:
                error_message = f"抱歉，处理您的请求时出现错误：{error_msg}"

            add_message_to_session(session_id, "assistant", error_message)
            log(f"[处理] 已添加错误消息到会话")

        finally:
            # 清除所有处理状态（添加诊断日志）
            log(f"[处理] 进入 finally 块 (ID: {processing_id})")

            log(f"[处理] 准备清除 pending_query...")
            st.session_state.pending_query = None
            log(f"[处理] 已清除 pending_query")

            log(f"[处理] 准备清除 processing...")
            st.session_state.processing = False
            log(f"[处理] 已清除 processing")

            log(f"[处理] 准备清除 processing_id...")
            st.session_state.processing_id = None
            log(f"[处理] 已清除 processing_id")

            log(f"[处理] 准备清除 processing_query...")
            st.session_state.processing_query = None
            log(f"[处理] 已清除 processing_query")

            if "current_query" in st.session_state:
                log(f"[处理] 准备删除 current_query...")
                del st.session_state.current_query
                log(f"[处理] 已删除 current_query")

            log(f"[处理] 🔓 所有处理状态已清除 (ID: {processing_id})")

            # 刷新以显示助手回答
            log(f"[处理] 准备执行 st.rerun() 显示结果...")
            st.rerun()
            log(f"[处理] st.rerun() 已调用")

    elif pending_query and not is_processing:
        # 异常状态：有 pending_query 但 processing=False
        log(f"[UI] ⚠️ 检测到异常状态：pending_query 存在但 processing=False")
        log(f"[UI] 修正状态：设置 processing=True")
        st.session_state.processing = True
        st.session_state.processing_id = str(time.time())
        st.session_state.processing_query = pending_query  # 同步处理查询
        st.rerun()

    # 用户输入框（根据处理状态控制可用性）
    if not is_processing:
        # 正常状态：可以输入
        user_input = st.chat_input(
            "请输入您的问题...",
            max_chars=2000
        )

        # 用户输入处理
        if user_input and user_input.strip():
            # 设置待处理查询和处理锁（立即设置 processing=True）
            st.session_state.pending_query = user_input.strip()
            st.session_state.processing = True
            current_id = str(time.time())
            st.session_state.processing_id = current_id
            st.session_state.processing_query = user_input.strip()  # 记录正在处理的查询

            log(f"[输入] 用户输入: {user_input.strip()}")
            log(f"[输入] 🔒 已设置处理锁 (ID: {current_id})")
            log(f"[输入] 📝 已设置 processing_query: {repr(user_input.strip())}")

            # 添加用户消息到会话
            add_message_to_session(session_id, "user", user_input.strip())
            log(f"[输入] 已添加用户消息到会话")

            # 刷新以显示用户消息和禁用输入框
            log(f"[输入] 准备执行 st.rerun() (开始处理)")
            st.rerun()
    else:
        # 处理中：显示禁用状态的输入框
        st.chat_input(
            "⏳ 正在处理中，请稍候...",
            max_chars=2000,
            disabled=True
        )


def render_message(message: Dict[str, Any]):
    """渲染单条消息"""
    role = message.get("role", "user")
    content = message.get("content", "")
    timestamp = message.get("timestamp", "")

    if role == "user":
        render_user_message(content, timestamp)
    else:
        render_assistant_message(message)


def render_user_message(content: str, timestamp: str):
    """渲染用户消息"""
    with st.chat_message("user", avatar="👤"):
        st.markdown(content)
        if timestamp:
            st.caption(f"🕐 {format_timestamp(timestamp)}")


def render_assistant_message(message: Dict[str, Any]):
    """渲染助手消息"""
    content = message.get("content", "")
    timestamp = message.get("timestamp", "")
    processing_time = message.get("processing_time")
    layer = message.get("layer")
    sources = message.get("sources")
    processing_mode = message.get("processing_mode")
    doc_sources = message.get("doc_sources", [])
    processing_metadata = message.get("processing_metadata", {})

    with st.chat_message("assistant", avatar="🤖"):
        st.markdown(content)

        # 显示元数据
        if timestamp or processing_time or layer or processing_mode:
            metadata_cols = st.columns(4)

            with metadata_cols[0]:
                if timestamp:
                    st.caption(f"🕐 {format_timestamp(timestamp)}")

            with metadata_cols[1]:
                if processing_time:
                    st.caption(f"⏱️ {processing_time:.2f}s")
                elif processing_mode:
                    # 显示处理模式
                    mode_names = {
                        "reactive": "⚡ 快速响应",
                        "deliberative": "🧠 深度思考",
                        "batch": "📦 批量处理"
                    }
                    st.caption(mode_names.get(processing_mode, processing_mode))

            with metadata_cols[2]:
                if doc_sources:
                    st.caption(f"📄 {len(doc_sources)} 个文档")

            with metadata_cols[3]:
                if processing_metadata and "report_filepath" in processing_metadata:
                    st.caption("📊 报告已生成")

                # 如果有旧的layer字段，也显示
                if layer and not processing_mode:
                    layer_names = {
                        "reactive": "⚡ 快速响应",
                        "deliberative": "🧠 深度思考"
                    }
                    st.caption(layer_names.get(layer, layer))

        # 显示文档来源（优先使用doc_sources）
        sources_to_show = doc_sources if doc_sources else sources
        if sources_to_show:
            with st.expander("📚 参考来源"):
                for i, source in enumerate(sources_to_show[:10], 1):  # 最多显示10个
                    if isinstance(source, dict):
                        st.markdown(f"**{i}.** {source.get('filename', 'Unknown')}")
                        if source.get('page'):
                            st.caption(f"页码: {source['page']}")
                    else:
                        st.markdown(f"**{i}.** {source}")
                if len(sources_to_show) > 10:
                    st.caption(f"... 还有 {len(sources_to_show) - 10} 个文档")

        # 显示报告路径（如果有）
        if processing_metadata and "report_filepath" in processing_metadata:
            report_path = processing_metadata["report_filepath"]
            st.info(f"📊 分析报告已生成: `{report_path}`")


def format_timestamp(timestamp: str) -> str:
    """格式化时间戳"""
    try:
        from datetime import datetime
        dt = datetime.fromisoformat(timestamp)
        return dt.strftime("%H:%M:%S")
    except:
        return timestamp
