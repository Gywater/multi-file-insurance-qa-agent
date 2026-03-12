"""
数据收集节点

为深度分析收集更多相关文档和信息
参考：hybrid_wealth_advisor_langgraph.py 第383-412行
"""
from typing import Dict, Any, List
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from agents.state import InsuranceQAState
from agents.langchain_integration import create_llm
from rag.llamaindex_retriever import llamaindex_retrieve
from utils.logger import setup_logging, log

logger = setup_logging()


# 数据收集Prompt模板
DATA_COLLECTION_PROMPT = """你是数据收集模块。请确定需要收集哪些信息进行深入分析。

用户查询: {user_query}

请确定需要收集的数据类型，例如：
- 保险产品信息（保障范围、保额、保费等）
- 条款和细则（责任免除、免赔额等）
- 适用场景（企业类型、行业等）
- 理赔案例或流程
- 其他相关信息

返回JSON格式：
{{
    "required_data_types": [
        "产品基本信息",
        "保障范围详情",
        ...
    ],
    "data_sources": [
        "产品说明书",
        "保险条款",
        ...
    ],
    "data_requirements": "简要说明需要收集哪些信息"
}}
"""


def collect_data_node(state: InsuranceQAState) -> InsuranceQAState:
    """
    数据收集节点：收集进行深度分析所需的数据

    这是深度分析流程的第一步，负责：
    1. 确定需要收集的数据类型
    2. 检索更多相关文档（top_k=10）
    3. 为后续分析准备数据

    Args:
        state: 当前状态

    Returns:
        更新后的状态（包含retrieved_docs、doc_sources等）
    """
    log(f"[数据收集] 开始收集数据: {state['user_query'][:50]}...")

    try:
        # 使用LlamaIndex检索更多文档
        log(f"[数据收集] 执行检索（top_k=10）...")
        docs = llamaindex_retrieve(state["user_query"], top_k=10)

        if not docs:
            log(f"[数据收集] 未检索到相关文档")
            return {
                **state,
                "retrieved_docs": [],
                "doc_sources": [],
                "current_phase": "data_collection_completed",
                "error": "未检索到相关文档，无法进行深度分析"
            }

        log(f"[数据收集] 检索到 {len(docs)} 个文档")

        # 调用LLM确定数据需求
        llm = create_llm(temperature=0.1)
        prompt = ChatPromptTemplate.from_template(DATA_COLLECTION_PROMPT)
        chain = prompt | llm | JsonOutputParser()

        result = chain.invoke({
            "user_query": state["user_query"]
        })

        log(f"[数据收集] 数据需求: {result.get('data_requirements', '无')}")

        # 格式化检索结果
        retrieved_docs = []
        sources = set()

        for doc in docs:
            file_name = doc.metadata.get('file_name', '未知')
            sources.add(file_name)

            retrieved_docs.append({
                "text": doc.page_content,
                "metadata": doc.metadata
            })

        # 更新状态
        return {
            **state,
            "retrieved_docs": retrieved_docs,
            "doc_sources": list(sources),
            "processing_metadata": {
                **state.get("processing_metadata", {}),
                "data_collection": {
                    "required_data_types": result.get("required_data_types", []),
                    "data_sources": result.get("data_sources", []),
                    "data_requirements": result.get("data_requirements", ""),
                    "docs_retrieved": len(docs)
                }
            },
            "current_phase": "data_collection_completed"
        }

    except Exception as e:
        log(f"[数据收集] 失败: {e}")
        import traceback
        traceback.print_exc()

        return {
            **state,
            "current_phase": "data_collection_completed",
            "error": f"数据收集失败: {str(e)}"
        }


if __name__ == "__main__":
    """测试代码"""
    print("=== 测试数据收集节点 ===\n")

    # 测试复杂查询
    state = {
        "user_query": "请详细分析雇主责任险和团体意外险的区别",
        "session_id": "test_001",
        "conversation_history": [],
        "query_type": "analytical",
        "processing_mode": "deliberative",
        "reasoning": "需要深度分析",
        "retrieved_docs": [],
        "doc_sources": [],
        "response": None,
        "processing_metadata": {},
        "current_turn": 1,
        "current_phase": "coordinator_completed",
        "error": None
    }

    try:
        result = collect_data_node(state)

        print(f"检索文档数: {len(result['retrieved_docs'])}")
        print(f"文档来源: {result['doc_sources']}")

        data_collection = result['processing_metadata'].get('data_collection', {})
        print(f"\n数据需求:")
        print(f"  需求说明: {data_collection.get('data_requirements', '无')}")
        print(f"  数据类型: {data_collection.get('required_data_types', [])}")
        print(f"\n[OK] 数据收集节点测试完成")

    except Exception as e:
        print(f"\n[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()
