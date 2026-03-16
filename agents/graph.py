"""
LangGraph工作流构建

创建保险智能问答的LangGraph工作流
参考：hybrid_wealth_advisor_langgraph.py 第497-545行

优化：集成记忆压缩节点
"""
from typing import Dict, Any
from langgraph.graph import StateGraph, END

from agents.state import InsuranceQAState
from agents.nodes import (
    coordinator_node,
    reactive_node,
    collect_data_node,
    analyze_node,
    recommend_node,
)
from agents.nodes.memory_compress import memory_compress_node
from utils.logger import setup_logging, log

logger = setup_logging()


def route_by_processing_mode(state: InsuranceQAState) -> str:
    """
    根据处理模式决定下一步

    Args:
        state: 当前状态

    Returns:
        下一个节点的名称
    """
    processing_mode = state.get("processing_mode")
    log(f"[路由] 处理模式: {processing_mode}")

    if processing_mode == "reactive":
        return "reactive"
    else:
        return "collect_data"


def create_insurance_qa_workflow():
    """
    创建保险问答LangGraph工作流

    工作流结构（优化后）：
    1. memory_compress (记忆压缩) - 压缩长对话历史
    2. coordinator (协调层) - 评估查询类型和复杂度
       ├─ reactive (快速响应) - 处理简单查询
       └─ collect_data (数据收集) - 深度分析流程
          ├─ analyze (深度分析)
          └─ recommend (建议生成)

    优化内容：
    - 添加记忆压缩节点防止长对话token超限
    - 集成智能重试+降级机制

    Returns:
        编译后的StateGraph
    """
    log("[工作流] 创建保险问答LangGraph工作流（优化版）")

    # 创建状态图
    workflow = StateGraph(InsuranceQAState)

    # ============================================================
    # 添加节点
    # ============================================================
    # 新增：记忆压缩节点
    workflow.add_node("memory_compress", memory_compress_node)

    # 原有节点
    workflow.add_node("coordinator", coordinator_node)
    workflow.add_node("reactive", reactive_node)
    workflow.add_node("collect_data", collect_data_node)
    workflow.add_node("analyze", analyze_node)
    workflow.add_node("recommend", recommend_node)

    log("[工作流] 已添加6个节点（含记忆压缩）")

    # ============================================================
    # 设置入口点为记忆压缩
    # ============================================================
    workflow.set_entry_point("memory_compress")
    log("[工作流] 入口点: memory_compress")

    # ============================================================
    # 添加固定路径边：记忆压缩 → 协调层
    # ============================================================
    workflow.add_edge("memory_compress", "coordinator")
    log("[工作流] 添加边: memory_compress → coordinator")

    # ============================================================
    # 添加条件分支：根据处理模式路由
    # ============================================================
    workflow.add_conditional_edges(
        "coordinator",
        route_by_processing_mode,
        {
            "reactive": "reactive",
            "collect_data": "collect_data"
        }
    )
    log("[工作流] 添加条件分支: coordinator → reactive/collect_data")

    # ============================================================
    # 添加固定路径边
    # ============================================================
    # 反应式处理流程（直接结束）
    workflow.add_edge("reactive", END)
    log("[工作流] 添加边: reactive → END")

    # 深度分析流程（三步走）
    workflow.add_edge("collect_data", "analyze")
    workflow.add_edge("analyze", "recommend")
    workflow.add_edge("recommend", END)
    log("[工作流] 添加边: collect_data → analyze → recommend → END")

    # ============================================================
    # 编译工作流
    # ============================================================
    app = workflow.compile()
    log("[工作流] 工作流编译完成")

    return app


def format_workflow_graph(workflow) -> str:
    """
    格式化工作流图为Mermaid文本

    Args:
        workflow: 编译后的工作流

    Returns:
        Mermaid格式的流程图文本
    """
    try:
        mermaid_code = workflow.get_graph().draw_mermaid()
        return mermaid_code
    except Exception as e:
        return f"无法生成流程图: {e}"


def print_workflow_stats(workflow):
    """
    打印工作流统计信息

    Args:
        workflow: 编译后的工作流
    """
    try:
        graph = workflow.get_graph()
        print("\n工作流结构:")
        print(f"  节点数: {len(graph.nodes)}")
        print(f"  边数: {len(graph.edges)}")
        print(f"\n节点列表:")
        for node in graph.nodes:
            print(f"  - {node}")
    except Exception as e:
        print(f"无法获取统计信息: {e}")


# ============================================================
# 使用示例
# ============================================================

if __name__ == "__main__":
    """测试代码"""
    print("=== 测试LangGraph工作流 ===\n")

    try:
        # 创建工作流
        workflow = create_insurance_qa_workflow()
        print("[OK] 工作流创建成功\n")

        # 打印Mermaid流程图
        print("工作流图 (Mermaid格式):")
        print("="*60)
        mermaid_code = format_workflow_graph(workflow)
        print(mermaid_code)
        print("="*60 + "\n")

        # 打印统计信息
        print_workflow_stats(workflow)

        # 测试运行：简单查询
        print("\n测试1：简单查询（反应式）")
        print("-"*60)
        initial_state_1 = {
            "user_query": "雇主责任险是什么？",
            "session_id": "test_001",
            "conversation_history": [],
            "query_type": None,
            "processing_mode": None,
            "reasoning": None,
            "retrieved_docs": [],
            "doc_sources": [],
            "response": None,
            "processing_metadata": {},
            "current_turn": 1,
            "current_phase": None,
            "error": None
        }

        try:
            result_1 = workflow.invoke(initial_state_1)
            print(f"查询类型: {result_1['query_type']}")
            print(f"处理模式: {result_1['processing_mode']}")
            print(f"响应长度: {len(result_1.get('response', ''))} 字")
            print(f"[OK] 简单查询测试完成")
        except Exception as e:
            print(f"[ERROR] 简单查询测试失败: {e}")

        # 测试运行：复杂查询
        print("\n" + "="*60 + "\n")
        print("测试2：复杂查询（深度分析）")
        print("-"*60)
        initial_state_2 = {
            "user_query": "请详细分析雇主责任险和团体意外险的区别，并给出选择建议",
            "session_id": "test_002",
            "conversation_history": [],
            "query_type": None,
            "processing_mode": None,
            "reasoning": None,
            "retrieved_docs": [],
            "doc_sources": [],
            "response": None,
            "processing_metadata": {},
            "current_turn": 1,
            "current_phase": None,
            "error": None
        }

        try:
            result_2 = workflow.invoke(initial_state_2)
            print(f"查询类型: {result_2['query_type']}")
            print(f"处理模式: {result_2['processing_mode']}")
            print(f"经过阶段: {result_2['current_phase']}")
            print(f"响应长度: {len(result_2.get('response', ''))} 字")
            print(f"[OK] 复杂查询测试完成")
        except Exception as e:
            print(f"[ERROR] 复杂查询测试失败: {e}")
            import traceback
            traceback.print_exc()

    except Exception as e:
        print(f"\n[ERROR] 工作流创建失败: {e}")
        import traceback
        traceback.print_exc()
