"""
建议生成节点

根据深入分析结果提供最终建议
参考：hybrid_wealth_advisor_langgraph.py 第456-494行
"""
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from agents.state import InsuranceQAState
from agents.langchain_integration import create_llm
from utils.logger import setup_logging, log

logger = setup_logging()


# 建议生成Prompt模板
RECOMMENDATION_PROMPT = """你是建议生成模块。请根据深入分析结果为用户提供最终建议。

用户查询: {user_query}

分析结果:
{analysis_results}

请提供专业、详细、易懂的建议，包括：

1. 总体概述
   - 简要回应用户的查询
   - 总结核心发现

2. 详细分析
   - 基于分析结果展开说明
   - 引用具体的信息点

3. 具体建议（如适用）
   - 根据分析给出可操作的建议
   - 列出关键要点

4. 注意事项
   - 提醒需要注意的风险或限制
   - 建议的适用范围

5. 后续行动建议（如适用）
   - 建议的下一步行动
   - 需要进一步了解的信息

语言要求：
- 专业但易懂
- 结构清晰
- 逻辑连贯
- 避免过多专业术语

返回格式为自然语言文本，适合直接呈现给用户。
"""


def recommend_node(state: InsuranceQAState) -> InsuranceQAState:
    """
    建议生成节点：生成投资建议和行动计划

    这是深度分析流程的第三步，也是最后一步，负责：
    1. 基于分析结果生成最终建议
    2. 组织成结构化、易读的文本
    3. 提供可操作的建议

    Args:
        state: 当前状态

    Returns:
        更新后的状态（包含最终response）
    """
    log(f"[建议生成] 生成建议: {state['user_query'][:50]}...")

    try:
        # 确保分析结果已存在
        if "analysis" not in state.get("processing_metadata", {}):
            log(f"[建议生成] 缺少分析结果")
            # 如果没有分析结果，使用检索文档直接生成
            return _generate_response_without_analysis(state)

        analysis = state["processing_metadata"]["analysis"]
        log(f"[建议生成] 基于分析结果生成建议")

        # 准备分析结果文本
        analysis_text = f"""
问题理解: {analysis.get('problem_understanding', '无')}

关键信息:
{chr(10).join(f"- {point}" for point in analysis.get('key_points', []))}

对比分析:
{analysis.get('comparison', '无对比分析')}

风险提示:
{chr(10).join(f"- {risk}" for risk in analysis.get('risk_warnings', []))}
"""

        # 调用LLM生成建议
        llm = create_llm(temperature=0.3)
        prompt = ChatPromptTemplate.from_template(RECOMMENDATION_PROMPT)
        chain = prompt | llm | StrOutputParser()

        response = chain.invoke({
            "user_query": state["user_query"],
            "analysis_results": analysis_text
        })

        log(f"[建议生成] 建议生成完成，长度: {len(response)} 字")

        # 更新状态
        return {
            **state,
            "response": response,
            "current_phase": "recommendation_completed"
        }

    except Exception as e:
        log(f"[建议生成] 失败: {e}")
        import traceback
        traceback.print_exc()

        # 降级处理：直接返回检索结果
        return _generate_fallback_response(state, str(e))


def _generate_response_without_analysis(state: InsuranceQAState) -> InsuranceQAState:
    """
    在没有分析结果的情况下直接生成响应

    Args:
        state: 当前状态

    Returns:
        更新后的状态
    """
    log(f"[建议生成] 直接基于检索结果生成响应")

    try:
        # 准备检索结果
        if not state.get("retrieved_docs"):
            return {
                **state,
                "response": "抱歉，没有找到相关信息来回答您的问题。",
                "current_phase": "recommendation_completed"
            }

        # 简化Prompt，直接生成回答
        simplified_prompt = """请根据以下检索到的文档回答用户问题。

用户问题: {user_query}

检索到的文档:
{retrieved_docs}

请提供详细、专业的回答。
"""

        context = "\n\n".join([
            f"{doc['metadata'].get('file_name', '未知')}:\n{doc['text'][:500]}"
            for doc in state["retrieved_docs"][:3]
        ])

        llm = create_llm(temperature=0.3)
        prompt = ChatPromptTemplate.from_template(simplified_prompt)
        chain = prompt | llm | StrOutputParser()

        response = chain.invoke({
            "user_query": state["user_query"],
            "retrieved_docs": context
        })

        return {
            **state,
            "response": response,
            "current_phase": "recommendation_completed"
        }

    except Exception as e:
        return _generate_fallback_response(state, str(e))


def _generate_fallback_response(state: InsuranceQAState, error_msg: str) -> InsuranceQAState:
    """
    生成降级响应

    Args:
        state: 当前状态
        error_msg: 错误信息

    Returns:
        包含错误信息的响应
    """
    return {
        **state,
        "response": f"抱歉，处理您的请求时遇到问题：{error_msg}\n\n请尝试重新表述您的问题或联系人工客服。",
        "current_phase": "recommendation_completed",
        "error": f"建议生成失败: {error_msg}"
    }


if __name__ == "__main__":
    """测试代码"""
    print("=== 测试建议生成节点 ===\n")

    # 测试场景1：有分析结果
    print("场景1：有分析结果")
    state1 = {
        "user_query": "雇主责任险和团体意外险有什么区别？",
        "session_id": "test_001",
        "conversation_history": [],
        "query_type": "analytical",
        "processing_mode": "deliberative",
        "reasoning": "需要对比分析",
        "retrieved_docs": [
            {"text": "文档内容1", "metadata": {"file_name": "doc1.txt"}},
            {"text": "文档内容2", "metadata": {"file_name": "doc2.txt"}}
        ],
        "doc_sources": ["doc1.txt", "doc2.txt"],
        "response": None,
        "processing_metadata": {
            "analysis": {
                "problem_understanding": "用户想了解两个险种的区别",
                "key_points": [
                    "保障对象不同",
                    "保障范围不同",
                    "理赔条件不同"
                ],
                "comparison": {
                    "雇主责任险": "保障员工",
                    "团体意外险": "保障意外伤害"
                },
                "risk_warnings": [
                    "注意免责条款",
                    "注意投保条件"
                ]
            }
        },
        "current_turn": 1,
        "current_phase": "analyze_completed",
        "error": None
    }

    try:
        result1 = recommend_node(state1)
        print(f"响应长度: {len(result1['response'])} 字")
        print(f"响应预览:\n{result1['response'][:300]}...")
        print(f"\n[OK] 建议生成节点测试完成（场景1）")
    except Exception as e:
        print(f"[ERROR] 场景1测试失败: {e}")

    # 测试场景2：无分析结果
    print("\n" + "="*60 + "\n")
    print("场景2：无分析结果（降级处理）")
    state2 = {
        **state1,
        "processing_metadata": {},
        "current_phase": "data_collection_completed"
    }

    try:
        result2 = recommend_node(state2)
        print(f"响应长度: {len(result2['response'])} 字")
        print(f"[OK] 建议生成节点测试完成（场景2）")
    except Exception as e:
        print(f"[ERROR] 场景2测试失败: {e}")
        import traceback
        traceback.print_exc()
