"""
保险智能问答助手 - Streamlit 应用

多文件智能问答系统的 Web 界面
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import streamlit as st

from ui.session import init_session_state
from ui.sidebar import render_sidebar
from ui.chat import render_chat


def main():
    """主函数"""
    # 页面配置
    st.set_page_config(
        page_title="保险智能问答助手",
        page_icon="🛡️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # 初始化会话状态
    init_session_state()

    # 渲染侧边栏
    render_sidebar()

    # 主页面
    render_chat()


if __name__ == "__main__":
    main()
