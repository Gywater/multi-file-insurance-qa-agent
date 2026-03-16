"""
侧边栏组件

包含会话列表、API状态、文档管理等
"""
import streamlit as st
from pathlib import Path

from ui.session import (
    get_current_session_id,
    set_current_session_id,
    create_new_session,
    delete_session,
    rename_session,
    get_all_sessions,
    export_session,
    reset_session
)
from frontend.api_client import get_api_client


def render_sidebar():
    """渲染侧边栏"""
    with st.sidebar:
        # 标题和 Logo
        st.markdown("# 🛡️ 保险智能助手")
        st.markdown("---")

        # ============================================================
        # API状态部分
        # ============================================================
        st.markdown("### 🔌 API状态")

        try:
            api_client = get_api_client()

            # 尝试健康检查
            health = api_client.health_check()
            st.success(f"✅ **API连接正常**")
            st.caption(f"后端: {health.get('backend', 'FastAPI')}")

            # 获取文档状态
            doc_status = api_client.get_documents_status()
            st.caption(f"📄 文档总数: **{doc_status.get('total_docs', 0)}**")

            # 显示最后更新时间
            last_updated = doc_status.get('last_updated', '')
            if last_updated:
                # 只显示日期部分
                update_date = last_updated.split('T')[0] if 'T' in last_updated else last_updated[:10]
                st.caption(f"🕐 最后更新: {update_date}")

        except Exception as e:
            st.error(f"❌ **API连接失败**")
            st.caption(f"错误: {str(e)[:50]}...")
            st.info("💡 请确保FastAPI后端正在运行")

        st.markdown("---")

        # ============================================================
        # 文档管理部分
        # ============================================================
        st.markdown("### 📁 文档管理")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("🔄 重载", use_container_width=True, help="重新加载文档"):
                try:
                    with st.spinner("正在重新加载..."):
                        api_client = get_api_client()
                        result = api_client.reload_documents(force=False)

                    if result.get('success'):
                        st.success(f"✅ 处理了 **{result.get('files_processed', 0)}** 个文件")

                        # 显示错误（如果有）
                        if result.get('errors'):
                            with st.expander(f"⚠️ {len(result['errors'])} 个文件出错"):
                                for error in result['errors'][:5]:
                                    st.error(error)
                                if len(result['errors']) > 5:
                                    st.caption(f"... 还有 {len(result['errors']) - 5} 个错误")
                    else:
                        st.error(f"❌ 失败: {result.get('error', 'Unknown error')}")

                except Exception as e:
                    st.error(f"❌ 重载失败: {e}")

        with col2:
            if st.button("♻️ 重建", use_container_width=True, help="强制重建索引"):
                try:
                    with st.spinner("正在重建索引..."):
                        api_client = get_api_client()
                        result = api_client.reload_documents(force=True)

                    if result.get('success'):
                        st.success(f"✅ 重建完成")
                        st.caption(f"处理了 **{result.get('files_processed', 0)}** 个文件")
                    else:
                        st.error(f"❌ 失败: {result.get('error', 'Unknown error')}")

                except Exception as e:
                    st.error(f"❌ 重建失败: {e}")

        st.markdown("---")

        # ============================================================
        # 会话管理
        # ============================================================
        st.markdown("### 💬 会话管理")

        # 新建会话按钮
        if st.button("➕ 新建对话", use_container_width=True):
            session_id = create_new_session()
            set_current_session_id(session_id)
            st.rerun()

        st.markdown("---")

        # 会话列表
        sessions = get_all_sessions()
        current_session_id = get_current_session_id()

        for session_id, session_info in sessions.items():
            session_name = session_info["name"]
            message_count = len(session_info["messages"])

            # 显示会话名称和消息数量
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                if st.button(session_name, key=f"session_{session_id}", use_container_width=True):
                    set_current_session_id(session_id)
                    st.rerun()
            with col2:
                if st.button("✏️", key=f"rename_{session_id}", help="重命名"):
                    st.session_state[f"renaming_{session_id}"] = True
            with col3:
                # 默认对话不能删除，其他会话都可以删除
                can_delete = session_id != "default"
                if can_delete and st.button("🗑️", key=f"delete_{session_id}", help="删除"):
                    st.session_state[f"confirm_delete_{session_id}"] = True

            # 重命名输入框
            if st.session_state.get(f"renaming_{session_id}", False):
                new_name = st.text_input("新名称:", key=f"rename_input_{session_id}")
                col_confirm, col_cancel = st.columns(2)
                with col_confirm:
                    if st.button("确认", key=f"confirm_rename_{session_id}"):
                        if new_name:
                            rename_session(session_id, new_name)
                            del st.session_state[f"renaming_{session_id}"]
                            st.rerun()
                with col_cancel:
                    if st.button("取消", key=f"cancel_rename_{session_id}"):
                        del st.session_state[f"renaming_{session_id}"]
                        st.rerun()

            # 删除确认对话框
            if st.session_state.get(f"confirm_delete_{session_id}", False):
                st.warning(f"确定要删除会话 '{session_name}' 吗？")
                col_confirm, col_cancel = st.columns(2)
                with col_confirm:
                    if st.button("确认删除", key=f"confirm_delete_{session_id}", type="primary"):
                        delete_session(session_id)
                        del st.session_state[f"confirm_delete_{session_id}"]
                        st.rerun()
                with col_cancel:
                    if st.button("取消", key=f"cancel_delete_{session_id}"):
                        del st.session_state[f"confirm_delete_{session_id}"]
                        st.rerun()

        st.markdown("---")

        # 当前会话操作
        st.markdown("### ⚙️ 当前会话")

        current_session = sessions.get(current_session_id, {})
        message_count = len(current_session.get("messages", []))

        st.caption(f"消息数: {message_count}")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 清空对话", use_container_width=True):
                reset_session(current_session_id)
        with col2:
            if st.button("📥 导出对话", use_container_width=True):
                markdown_text = export_session(current_session_id)
                st.download_button(
                    label="下载 MD",
                    data=markdown_text,
                    file_name=f"对话_{current_session_id}.md",
                    mime="text/markdown",
                    use_container_width=True
                )

        st.markdown("---")

        # 系统信息
        st.markdown("### ℹ️ 系统信息")

        st.caption(f"**模型**: qwen-plus")
        st.caption(f"**版本**: v1.0.0")
        st.caption(f"**状态**: ✅ 运行中")

        st.markdown("---")

        # 统计信息
        if message_count > 0:
            st.markdown("### 📊 对话统计")

            user_msgs = sum(1 for msg in current_session.get("messages", []) if msg["role"] == "user")
            ai_msgs = sum(1 for msg in current_session.get("messages", []) if msg["role"] == "assistant")

            st.metric("用户消息", user_msgs)
            st.metric("助手回复", ai_msgs)
            st.metric("总消息", message_count)
