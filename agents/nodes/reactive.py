"""
反应式处理节点

快速响应简单查询，使用LlamaIndex检索并生成简洁回答
参考：hybrid_wealth_advisor_langgraph.py 第254-380行
"""
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from agents.state import InsuranceQAState
from agents.langchain_integration import create_llm
from rag.llamaindex_retriever import llamaindex_retrieve
from utils.logger import setup_logging, log

logger = setup_logging()


# 反应式处理Prompt模板
REACTIVE_PROMPT = """你是保险智能助手，请快速准确地回答用户问题。

用户查询: {user_query}

检索到的相关文档:
{retrieved_docs}

请提供简洁准确的回答，注意：
1. 直接回答问题，不要过多展开
2. 如果文档中有相关信息，请引用文档内容
3. 如果文档中没有相关信息，请如实说明
4. 回答要专业、友好、易懂
5. 控制在200字以内（简单查询）或500字以内（稍复杂查询）

回答格式：
[直接回答]
（简要回答用户的问题）

[参考来源]
（列出参考的文档名称）
"""


def reactive_node(state: InsuranceQAState) -> InsuranceQAState:
    """
    反应式处理节点：快速响应简单查询

    用于处理以下类型的查询：
    - 产品信息查询
    - 价格查询
    - 简单问题
    - 条款解释

    特点：
    - 快速检索（top_k=3）
    - 简洁回答
    - 直接响应

    Args:
        state: 当前状态

    Returns:
        更新后的状态（包含response、doc_sources等）
    """
    log(f"[反应式] 处理查询: {state['user_query'][:50]}...")

    try:
        # 使用LlamaIndex检索
        log(f"[反应式] 执行检索...")
        docs = llamaindex_retrieve(state["user_query"], top_k=3)

        if not docs:
            log(f"[反应式] 未检索到相关文档")
            return {
                **state,
                "response": "抱歉，我没有找到相关文档来回答您的问题。请尝试其他问题或联系人工客服。",
                "doc_sources": [],
                "processing_metadata": {
                    "mode": "reactive",
                    "docs_retrieved": 0,
                    "error": "未检索到相关文档"
                },
                "current_phase": "reactive_completed"
            }

        log(f"[反应式] 检索到 {len(docs)} 个文档")

        # 格式化检索结果
        context_parts = []
        sources = set()

        for i, doc in enumerate(docs, 1):
            file_name = doc.metadata.get('file_name', '未知')
            score = doc.metadata.get('score', 0)
            content = doc.page_content

            sources.add(file_name)
            context_parts.append(
                f"[文档 {i}] {file_name} (相似度: {score:.4f})\n{content[:500]}"
            )

        context = "\n\n".join(context_parts)
        log(f"[反应式] 检索上下文长度: {len(context)} 字符")

        # 调用LLM生成回答
        llm = create_llm(temperature=0.3)
        prompt = ChatPromptTemplate.from_template(REACTIVE_PROMPT)
        chain = prompt | llm | StrOutputParser()

        response = chain.invoke({
            "user_query": state["user_query"],
            "retrieved_docs": context
        })

        log(f"[反应式] 生成回答，长度: {len(response)} 字")

        # 更新状态
        return {
            **state,
            "response": response,
            "doc_sources": list(sources),
            "retrieved_docs": [
                {
                    "text": doc.page_content,
                    "metadata": doc.metadata
                }
                for doc in docs
            ],
            "processing_metadata": {
                "mode": "reactive",
                "docs_retrieved": len(docs),
                "avg_similarity": sum(
                    doc.metadata.get('score', 0) for doc in docs
                ) / len(docs)
            },
            "current_phase": "reactive_completed"
        }

    except Exception as e:
        log(f"[反应式] 处理失败: {e}")
        import traceback
        traceback.print_exc()

        # 返回错误响应
        return {
            **state,
            "response": f"抱歉，处理您的问题时出错：{str(e)}",
            "doc_sources": [],
            "processing_metadata": {
                "mode": "reactive",
                "error": str(e)
            },
            "current_phase": "reactive_completed",
            "error": f"反应式处理失败: {str(e)}"
        }


if __name__ == "__main__":
    """测试代码"""
    print("=== 测试反应式处理节点 ===\n")

    # 测试简单查询
    state = {
        "user_query": "雇主责任险的保障范围是什么？",
        "session_id": "test_001",
        "conversation_history": [],
        "query_type": "emergency",
        "processing_mode": "reactive",
        "reasoning": "简单查询",
        "retrieved_docs": [],
        "doc_sources": [],
        "response": None,
        "processing_metadata": {},
        "current_turn": 1,
        "current_phase": "coordinator_completed",
        "error": None
    }

    try:
        result = reactive_node(state)

        print(f"处理模式: {result['processing_metadata'].get('mode')}")
        print(f"检索文档数: {result['processing_metadata'].get('docs_retrieved')}")
        print(f"文档来源: {result['doc_sources']}")
        print(f"\n回答:\n{result['response'][:200]}...")
        print(f"\n[OK] 反应式节点测试完成")

    except Exception as e:
        print(f"\n[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()
