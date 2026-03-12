"""
深度分析节点

对收集的数据进行深入分析
参考：hybrid_wealth_advisor_langgraph.py 第415-453行
"""
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from agents.state import InsuranceQAState
from agents.langchain_integration import create_llm
from utils.logger import setup_logging, log

logger = setup_logging()


# 深度分析Prompt模板
ANALYSIS_PROMPT = """你是深度分析引擎。请根据收集的数据对用户的查询进行深入分析。

用户查询: {user_query}

检索到的文档内容:
{retrieved_docs}

请提供全面的分析，包括：

1. 问题理解:
   - 用户想要了解什么
   - 问题的核心关注点是什么

2. 关键信息提取:
   - 从文档中提取3-5个关键点
   - 每个关键点都要有文档依据

3. 对比分析（如适用）:
   - 如果涉及多个产品或方案，进行对比
   - 列出各自的优缺点

4. 风险提示:
   - 列出需要注意的风险点或限制条件

返回JSON格式：
{{
    "problem_understanding": "问题理解",
    "key_points": [
        "关键点1",
        "关键点2",
        ...
    ],
    "comparison": {{
        "dimension1": "对比维度1",
        "dimension2": "对比维度2"
    }} // 如果有对比
    "risk_warnings": [
        "风险提示1",
        "风险提示2"
    ]
}}
"""


def analyze_node(state: InsuranceQAState) -> InsuranceQAState:
    """
    深度分析节点：进行深度投资分析

    这是深度分析流程的第二步，负责：
    1. 理解用户查询的核心需求
    2. 提取关键信息点
    3. 进行对比分析（如适用）
    4. 识别风险点

    Args:
        state: 当前状态

    Returns:
        更新后的状态（包含分析结果）
    """
    log(f"[深度分析] 开始分析: {state['user_query'][:50]}...")

    try:
        # 确保数据已收集
        if not state.get("retrieved_docs"):
            log(f"[深度分析] 缺少检索数据")
            return {
                **state,
                "current_phase": "analyze_completed",
                "error": "缺少检索数据，无法进行深度分析"
            }

        # 准备检索结果文本
        context_parts = []
        for i, doc in enumerate(state["retrieved_docs"][:5], 1):  # 只使用前5个
            file_name = doc["metadata"].get("file_name", "未知")
            content = doc["text"][:800]  # 截取前800字符
            context_parts.append(
                f"[文档 {i}] {file_name}\n{content}..."
            )

        context = "\n\n".join(context_parts)
        log(f"[深度分析] 分析上下文长度: {len(context)} 字符")

        # 调用LLM进行深度分析
        llm = create_llm(temperature=0.2)
        prompt = ChatPromptTemplate.from_template(ANALYSIS_PROMPT)
        chain = prompt | llm | JsonOutputParser()

        analysis_result = chain.invoke({
            "user_query": state["user_query"],
            "retrieved_docs": context
        })

        log(f"[深度分析] 分析完成")

        # 更新状态
        return {
            **state,
            "processing_metadata": {
                **state.get("processing_metadata", {}),
                "analysis": analysis_result
            },
            "current_phase": "analyze_completed"
        }

    except Exception as e:
        log(f"[深度分析] 失败: {e}")
        import traceback
        traceback.print_exc()

        return {
            **state,
            "current_phase": "analyze_completed",
            "error": f"深度分析失败: {str(e)}"
        }


if __name__ == "__main__":
    """测试代码"""
    print("=== 测试深度分析节点 ===\n")

    # 模拟已收集数据的场景
    state = {
        "user_query": "雇主责任险和团体意外险的区别",
        "session_id": "test_001",
        "conversation_history": [],
        "query_type": "analytical",
        "processing_mode": "deliberative",
        "reasoning": "需要对比分析",
        "retrieved_docs": [
            {
                "text": "雇主责任险保障范围：...",
                "metadata": {"file_name": "雇主责任险.txt", "score": 0.9}
            },
            {
                "text": "团体意外险保障范围：...",
                "metadata": {"file_name": "团体意外险.txt", "score": 0.85}
            }
        ],
        "doc_sources": ["雇主责任险.txt", "团体意外险.txt"],
        "response": None,
        "processing_metadata": {
            "data_collection": {
                "docs_retrieved": 2
            }
        },
        "current_turn": 1,
        "current_phase": "data_collection_completed",
        "error": None
    }

    try:
        result = analyze_node(state)

        analysis = result['processing_metadata'].get('analysis', {})
        print(f"问题理解: {analysis.get('problem_understanding', '无')}")
        print(f"关键点: {analysis.get('key_points', [])}")
        print(f"风险提示: {analysis.get('risk_warnings', [])}")
        print(f"\n[OK] 深度分析节点测试完成")

    except Exception as e:
        print(f"\n[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()
