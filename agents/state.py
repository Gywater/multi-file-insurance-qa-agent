"""
Agent状态定义

定义LangGraph工作流的状态类型
参考：hybrid_wealth_advisor_langgraph.py 第71-90行
"""
from typing import TypedDict, List, Dict, Any, Optional, Literal


class InsuranceQAState(TypedDict):
    """
    保险问答Agent状态

    用于LangGraph工作流的状态管理，包含所有节点间传递的数据
    """

    # ============================================================
    # 输入
    # ============================================================
    user_query: str                     # 用户查询
    session_id: str                     # 会话ID
    conversation_history: List[Dict]    # 对话历史

    # ============================================================
    # 记忆压缩（优化）
    # ============================================================
    compressed_summary: Optional[str]           # 压缩后的对话摘要
    compressed_recent_turns: Optional[List[Dict]]  # 压缩后的最近对话

    # ============================================================
    # 协调层输出
    # ============================================================
    query_type: Optional[Literal[
        "emergency",      # 紧急查询（产品信息、价格等）
        "informational",  # 信息查询（条款解释、政策说明）
        "analytical"      # 分析查询（方案设计、对比推荐）
    ]]

    processing_mode: Optional[Literal[
        "reactive",       # 快速响应模式
        "deliberative"    # 深度分析模式
    ]]

    reasoning: Optional[str]            # 决策理由

    # ============================================================
    # 检索结果
    # ============================================================
    retrieved_docs: List[Dict]          # 检索到的文档列表
    doc_sources: List[str]              # 文档来源列表

    # ============================================================
    # 处理结果
    # ============================================================
    response: Optional[str]             # 最终响应
    processing_metadata: Dict           # 处理元数据

    # ============================================================
    # 控制流
    # ============================================================
    current_turn: int                   # 当前对话轮次
    current_phase: Optional[str]        # 当前阶段
    error: Optional[str]                # 错误信息


def create_initial_state(
    user_query: str,
    session_id: str = "default",
    conversation_history: Optional[List[Dict]] = None
) -> InsuranceQAState:
    """
    创建初始状态

    Args:
        user_query: 用户查询
        session_id: 会话ID
        conversation_history: 对话历史（可选）

    Returns:
        初始状态字典
    """
    if conversation_history is None:
        conversation_history = []

    return {
        "user_query": user_query,
        "session_id": session_id,
        "conversation_history": conversation_history,

        # 记忆压缩（初始化为None）
        "compressed_summary": None,
        "compressed_recent_turns": None,

        # 协调层输出（初始化为None）
        "query_type": None,
        "processing_mode": None,
        "reasoning": None,

        # 检索结果
        "retrieved_docs": [],
        "doc_sources": [],

        # 处理结果
        "response": None,
        "processing_metadata": {},

        # 控制流
        "current_turn": len(conversation_history) + 1,
        "current_phase": None,
        "error": None
    }


def format_state_for_display(state: InsuranceQAState) -> str:
    """
    格式化状态用于显示

    Args:
        state: Agent状态

    Returns:
        格式化的状态字符串
    """
    lines = [
        "=" * 60,
        "Agent状态",
        "=" * 60,
        f"用户查询: {state['user_query']}",
        f"会话ID: {state['session_id']}",
        f"当前轮次: {state['current_turn']}",
        "",
        "协调层评估:",
        f"  查询类型: {state.get('query_type', '未评估')}",
        f"  处理模式: {state.get('processing_mode', '未评估')}",
        f"  决策理由: {state.get('reasoning', '无')}",
        "",
        "检索结果:",
        f"  文档数量: {len(state.get('retrieved_docs', []))}",
        f"  文档来源: {', '.join(state.get('doc_sources', [])[:3])}",
        "",
        "处理结果:",
        f"  当前阶段: {state.get('current_phase', '未开始')}",
        f"  响应长度: {len(state.get('response', ''))} 字",
        f"  错误: {state.get('error', '无')}",
        "=" * 60
    ]

    return "\n".join(lines)


if __name__ == "__main__":
    """测试代码"""
    print("=== 测试状态定义 ===\n")

    # 测试创建初始状态
    initial_state = create_initial_state(
        user_query="雇主责任险的保障范围是什么？",
        session_id="test_001"
    )

    print("初始状态创建成功:")
    print(format_state_for_display(initial_state))

    # 测试状态更新
    print("\n测试状态更新:\n")

    updated_state = {
        **initial_state,
        "query_type": "informational",
        "processing_mode": "reactive",
        "reasoning": "这是一个关于产品信息的查询，适合快速响应",
        "current_phase": "coordinator_completed"
    }

    print(format_state_for_display(updated_state))
