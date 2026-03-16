"""
建议生成节点

根据深入分析结果提供最终建议
参考：hybrid_wealth_advisor_langgraph.py 第456-494行

优化：
- 集成智能重试+降级的三层策略
- 异步报告生成（不阻塞用户响应）
"""
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import asyncio
from concurrent.futures import ThreadPoolExecutor

from agents.state import InsuranceQAState
from agents.langchain_integration import create_llm
from utils.logger import setup_logging, log
from utils.retry_handler import llm_call_with_retry

logger = setup_logging()

# 全局线程池（用于异步执行报告生成）
_report_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="report_generator")


# ============================================================
# 异步报告生成函数
# ============================================================

async def generate_report_async(report_params: Dict[str, Any]) -> str:
    """
    异步生成报告（在后台线程池中执行）

    Args:
        report_params: 报告生成参数

    Returns:
        报告文件路径
    """
    from tools.report_tool import generate_report

    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        _report_executor,
        lambda: generate_report.invoke(report_params)
    )


def submit_report_generation_async(
    question: str,
    answer: str,
    sources: list
) -> str:
    """
    提交异步报告生成任务（非阻塞）

    Args:
        question: 用户问题
        answer: AI回答
        sources: 文档来源列表

    Returns:
        任务ID（用于追踪）
    """
    import uuid
    task_id = str(uuid.uuid4())[:8]

    async def _run_and_log():
        try:
            log(f"[报告任务-{task_id}] 开始异步生成...")

            report_params = {
                "question": question,
                "answer": answer,
                "sources": sources,
                "output_format": "markdown",
                "filename": None  # 自动生成文件名
            }

            result = await generate_report_async(report_params)

            # 提取报告路径
            report_filepath = result.split(": ")[1].split("\n")[0]

            log(f"[报告任务-{task_id}] 报告生成完成: {report_filepath}")

            return report_filepath

        except Exception as e:
            log(f"[报告任务-{task_id}] 报告生成失败: {e}")
            return None

    # 创建异步任务
    try:
        loop = asyncio.get_event_loop()
        asyncio.create_task(_run_and_log())
    except RuntimeError:
        # 如果没有运行中的事件循环，在新线程中运行
        import threading
        thread = threading.Thread(
            target=lambda: asyncio.run(_run_and_log()),
            daemon=True,
            name=f"report_task_{task_id}"
        )
        thread.start()

    log(f"[报告任务-{task_id}] 已提交到后台执行")

    return task_id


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

    优化：集成智能重试+降级的三层策略
    - 网络错误：自动重试（最多2次，指数退避）
    - API错误：直接降级
    - 重试失败：使用降级响应

    Args:
        state: 当前状态

    Returns:
        更新后的状态（包含最终response）
    """
    log(f"[建议生成] 生成建议: {state['user_query'][:50]}...")

    # ============================================================
    # 准备元数据（记录重试信息）
    # ============================================================
    metadata = state.get("processing_metadata", {})

    try:
        # 确保分析结果已存在
        if "analysis" not in metadata:
            log(f"[建议生成] 缺少分析结果")
            # 如果没有分析结果，使用检索文档直接生成
            return _generate_response_without_analysis(state)

        analysis = metadata["analysis"]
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

        # ============================================================
        # 使用重试机制调用LLM
        # ============================================================
        llm = create_llm(temperature=0.3)
        prompt = ChatPromptTemplate.from_template(RECOMMENDATION_PROMPT)
        chain = prompt | llm | StrOutputParser()

        # 使用重试包装器
        try:
            response = llm_call_with_retry(
                chain.invoke,
                {
                    "user_query": state["user_query"],
                    "analysis_results": analysis_text
                },
                max_retries=2
            )

            # 记录成功信息
            metadata["llm_retry_count"] = 0
            metadata["llm_call_success"] = True

        except Exception as llm_error:
            # LLM调用失败，记录错误并降级
            error_msg = str(llm_error)
            error_type = type(llm_error).__name__

            log(f"[WARNING] LLM调用失败({error_type}): {error_msg}")

            # 检查是否是可重试错误
            is_retryable = any(keyword in error_msg.lower() for keyword in [
                "connection", "timeout", "network", "temporary",
                "连接", "超时", "网络", "临时"
            ])

            if is_retryable:
                log(f"[WARNING] 检测到可重试错误，但重试已耗尽，启用降级")
                metadata["llm_retry_exhausted"] = True
            else:
                log(f"[WARNING] 检测到不可重试错误，直接降级")
                metadata["llm_non_retryable_error"] = True

            metadata["llm_call_success"] = False
            metadata["llm_error_type"] = error_type
            metadata["llm_error_message"] = error_msg

            # 降级处理：尝试使用简化prompt重新生成
            log(f"[建议生成] 尝试降级处理...")
            return _generate_response_without_analysis(state, error_msg)

        log(f"[建议生成] 建议生成完成，长度: {len(response)} 字")

        # ============================================================
        # 如果是分析性查询，异步生成报告（不阻塞响应）
        # ============================================================
        if state.get("processing_mode") == "deliberative":
            try:
                log(f"[建议生成] 启动异步报告生成...")

                # 提交异步报告生成任务（非阻塞）
                task_id = submit_report_generation_async(
                    question=state["user_query"],
                    answer=response,
                    sources=state.get("doc_sources", [])
                )

                # 记录异步任务信息（不等待完成）
                metadata["report_generation_async"] = True
                metadata["report_generation_status"] = "pending"
                metadata["report_task_id"] = task_id
                metadata["report_generation_started"] = True

                log(f"[建议生成] 异步报告生成任务已提交 (ID: {task_id})")
                log(f"[建议生成] 用户响应已返回，报告在后台生成中...")

            except Exception as e:
                log(f"[WARNING] 异步报告生成启动失败: {e}")
                metadata["report_generation_failed"] = True
                metadata["report_error"] = str(e)
                metadata["report_generation_async"] = False

        # 更新状态（立即返回，不等待报告生成）
        return {
            **state,
            "response": response,
            "current_phase": "recommendation_completed",
            "processing_metadata": metadata
        }

    except Exception as e:
        # 意外错误：最终降级
        log(f"[ERROR] 建议生成失败: {e}")
        import traceback
        traceback.print_exc()

        metadata["unexpected_error"] = True
        metadata["unexpected_error_message"] = str(e)

        # 最终降级：返回友好的错误响应
        return _generate_fallback_response(state, str(e))


def _generate_response_without_analysis(
    state: InsuranceQAState,
    fallback_reason: str = None
) -> InsuranceQAState:
    """
    在没有分析结果的情况下直接生成响应（降级处理）

    Args:
        state: 当前状态
        fallback_reason: 降级原因（可选）

    Returns:
        更新后的状态
    """
    if fallback_reason:
        log(f"[建议生成] 降级处理: {fallback_reason}")
    else:
        log(f"[建议生成] 直接基于检索结果生成响应")

    metadata = state.get("processing_metadata", {})

    try:
        # 准备检索结果
        if not state.get("retrieved_docs"):
            metadata["fallback_reason"] = "no_docs"
            return {
                **state,
                "response": "抱歉，没有找到相关信息来回答您的问题。",
                "current_phase": "recommendation_completed",
                "processing_metadata": metadata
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

        # 降级调用也使用重试机制（但只重试1次，更快响应）
        try:
            response = llm_call_with_retry(
                chain.invoke,
                {
                    "user_query": state["user_query"],
                    "retrieved_docs": context
                },
                max_retries=1
            )

            metadata["fallback_success"] = True
            if fallback_reason:
                metadata["fallback_reason"] = fallback_reason

            return {
                **state,
                "response": response,
                "current_phase": "recommendation_completed",
                "processing_metadata": metadata
            }

        except Exception as e:
            # 降级也失败，使用最终fallback
            log(f"[WARNING] 降级处理也失败: {e}")
            metadata["fallback_failed"] = True
            metadata["fallback_error"] = str(e)
            return _generate_fallback_response(state, f"初始错误: {fallback_reason}; 降级错误: {e}")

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
