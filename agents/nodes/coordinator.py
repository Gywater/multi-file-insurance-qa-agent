"""
协调层节点

评估用户查询的类型和复杂度，决定使用哪种处理模式
参考：hybrid_wealth_advisor_langgraph.py 第212-251行
"""
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from agents.state import InsuranceQAState
from agents.langchain_integration import create_llm
from utils.logger import setup_logging, log

logger = setup_logging()


# 协调层Prompt模板
COORDINATOR_PROMPT = """你是保险智能助手的协调层。请评估用户查询的类型和复杂度。

用户查询: {user_query}

对话历史（如果有）:
{conversation_history}

请判断:

1. 查询类型 (query_type):
   - "emergency": 紧急查询，需要快速响应
     * 产品信息查询（如"雇主责任险是什么？"）
     * 价格查询（如"保费多少钱？"）
     * 简单问题（如"怎么投保？"）

   - "informational": 信息查询，需要特定领域知识
     * 条款解释（如"什么是免赔额？"）
     * 政策说明（如"理赔需要什么材料？"）
     * 流程说明（如"如何报案？"）

   - "analytical": 分析查询，需要深度分析
     * 方案设计（如"设计一份100人企业的保险方案"）
     * 对比分析（如"雇主责任险和团体意外险的区别"）
     * 综合建议（如"根据我的情况推荐合适的产品"）

2. 处理模式 (processing_mode):
   - "reactive": 适用于需要快速反应的简单查询
   - "deliberative": 适用于需要深度思考和分析的复杂查询

判断原则:
- 如果问题可以在30秒内回答清楚 → 使用 "reactive"
- 如果问题需要检索多个文档、进行对比分析、生成详细报告 → 使用 "deliberative"

返回JSON格式：
{{
    "query_type": "...",
    "processing_mode": "...",
    "reasoning": "决策理由的简要说明"
}}
"""


def coordinator_node(state: InsuranceQAState) -> InsuranceQAState:
    """
    协调层节点：评估查询类型和复杂度

    这是工作流的第一步，负责：
    1. 分析用户查询的意图
    2. 判断查询的类型（紧急/信息/分析）
    3. 决定使用哪种处理模式（快速响应/深度分析）

    Args:
        state: 当前状态

    Returns:
        更新后的状态（包含query_type、processing_mode、reasoning）
    """
    log(f"[协调层] 评估查询: {state['user_query'][:50]}...")

    try:
        # 创建LLM
        llm = create_llm(temperature=0.1)

        # 构建对话历史文本
        history_text = ""
        if state.get("conversation_history"):
            history_items = []
            for msg in state["conversation_history"][-3:]:  # 只显示最近3轮
                role = msg.get("role", "unknown")
                content = msg.get("content", "")[:100]
                history_items.append(f"{role}: {content}")
            history_text = "\n".join(history_items)
        else:
            history_text = "（无对话历史）"

        # 准备Prompt
        prompt = ChatPromptTemplate.from_template(COORDINATOR_PROMPT)

        # 构建输入
        input_data = {
            "user_query": state["user_query"],
            "conversation_history": history_text
        }

        # 调用LLM
        chain = prompt | llm | JsonOutputParser()
        result = chain.invoke(input_data)

        log(f"[协调层] 评估结果: {result}")

        # 确保有有效的结果
        query_type = result.get("query_type", "emergency")
        if query_type not in ["emergency", "informational", "analytical"]:
            query_type = "emergency"  # 默认使用紧急查询

        processing_mode = result.get("processing_mode", "reactive")
        if processing_mode not in ["reactive", "deliberative"]:
            processing_mode = "reactive"  # 默认使用快速响应

        reasoning = result.get("reasoning", "无理由")

        # 更新状态
        updated_state = {
            **state,
            "query_type": query_type,
            "processing_mode": processing_mode,
            "reasoning": reasoning,
            "current_phase": "coordinator_completed"
        }

        log(f"[协调层] 决策: {query_type} + {processing_mode}")
        log(f"[协调层] 理由: {reasoning}")

        return updated_state

    except Exception as e:
        log(f"[协调层] 评估失败: {e}")
        import traceback
        traceback.print_exc()

        # 出错时使用默认值
        return {
            **state,
            "query_type": "emergency",
            "processing_mode": "reactive",
            "reasoning": f"评估出错，使用默认模式: {str(e)}",
            "current_phase": "coordinator_completed",
            "error": f"协调层评估失败: {str(e)}"
        }


def should_use_reactive(state: InsuranceQAState) -> bool:
    """
    判断是否应该使用反应式处理

    Args:
        state: 当前状态

    Returns:
        是否使用反应式处理
    """
    return state.get("processing_mode") == "reactive"


def should_use_deliberative(state: InsuranceQAState) -> bool:
    """
    判断是否应该使用深度分析处理

    Args:
        state: 当前状态

    Returns:
        是否使用深度分析处理
    """
    return state.get("processing_mode") == "deliberative"


if __name__ == "__main__":
    """测试代码"""
    print("=== 测试协调层节点 ===\n")

    # 测试1：简单查询
    print("测试1：简单查询")
    state1 = {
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

    result1 = coordinator_node(state1)
    print(f"查询类型: {result1['query_type']}")
    print(f"处理模式: {result1['processing_mode']}")
    print(f"决策理由: {result1['reasoning']}\n")

    # 测试2：复杂查询
    print("测试2：复杂查询")
    state2 = {
        **state1,
        "user_query": "请详细分析雇主责任险和团体意外险的区别，并给出选择建议"
    }

    result2 = coordinator_node(state2)
    print(f"查询类型: {result2['query_type']}")
    print(f"处理模式: {result2['processing_mode']}")
    print(f"决策理由: {result2['reasoning']}\n")

    print("[OK] 协调层节点测试完成")
