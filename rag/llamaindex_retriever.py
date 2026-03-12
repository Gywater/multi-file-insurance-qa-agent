"""
LlamaIndex检索器

提供基于LlamaIndex的语义检索功能
参考：langchain-llamaindex-combined.py 第89-103行
"""
from typing import List, Optional, Dict, Any
from pathlib import Path

try:
    from llama_index.core import VectorStoreIndex
    from llama_index.core.retrievers import BaseRetriever
    from llama_index.core.schema import NodeWithScore, QueryBundle
    from llama_index.core.vector_stores import VectorStoreQuery
except ImportError as e:
    raise ImportError(
        f"无法导入LlamaIndex模块: {e}\n"
        "请确保已安装: pip install llama-index-core"
    )

from langchain_core.documents import Document as LCDocument

from rag.elasticsearch_vector_store import create_elasticsearch_vector_store
from rag.llamaindex_config import setup_llamaindex
from config.settings import get_settings
from utils.logger import setup_logging, log

logger = setup_logging()


def create_llamaindex_index(
    force_recreate: bool = False
) -> Optional[VectorStoreIndex]:
    """
    创建或加载LlamaIndex索引

    Args:
        force_recreate: 是否强制重建索引

    Returns:
        VectorStoreIndex实例，如果Elasticsearch中没有数据则返回None
    """
    settings = get_settings()

    # 初始化LlamaIndex
    setup_llamaindex()

    # 创建向量存储
    vector_store = create_elasticsearch_vector_store()

    # 检查索引是否存在
    if not vector_store.index_exists():
        log(f"[LlamaIndex] Elasticsearch索引不存在，请先运行文档索引")
        return None

    # 从现有向量存储创建索引
    try:
        log(f"[LlamaIndex] 从Elasticsearch创建索引")
        index = VectorStoreIndex.from_vector_store(vector_store)
        log(f"[LlamaIndex] 索引创建成功")
        return index
    except Exception as e:
        log(f"[LlamaIndex] 索引创建失败: {e}")
        raise


def llamaindex_retrieve(
    query: str,
    top_k: int = 5,
    index: Optional[VectorStoreIndex] = None
) -> List[LCDocument]:
    """
    使用LlamaIndex检索，返回LangChain Document格式

    这是LlamaIndex和LangChain之间的桥梁函数

    Args:
        query: 查询文本
        top_k: 返回最相似的K个结果
        index: VectorStoreIndex实例（可选，默认自动创建）

    Returns:
        LangChain Document列表

    示例:
        >>> docs = llamaindex_retrieve("雇主责任险的保障范围", top_k=5)
        >>> for doc in docs:
        ...     print(f"[{doc.metadata['score']}] {doc.metadata['file_name']}")
        ...     print(f"{doc.page_content[:100]}...")
    """
    # 创建或使用提供的索引
    if index is None:
        index = create_llamaindex_index()
        if index is None:
            log(f"[LlamaIndex] 无法创建索引，返回空结果")
            return []

    # 创建检索器
    retriever = index.as_retriever(
        similarity_top_k=top_k,
        # 可以添加更多检索参数
    )

    # 执行检索
    log(f"[LlamaIndex] 检索查询: {query}")
    log(f"[LlamaIndex] top_k={top_k}")

    try:
        nodes = retriever.retrieve(query)
        log(f"[LlamaIndex] 检索到 {len(nodes)} 个结果")

    except Exception as e:
        log(f"[LlamaIndex] 检索失败: {e}")
        return []

    # 转换为LangChain Document格式
    lc_docs = []
    for node in nodes:
        # 提取元数据
        metadata = {
            "score": round(node.score, 4) if hasattr(node, 'score') else None,
            "file_name": node.metadata.get("file_name", "未知"),
            "chunk_id": node.node_id,
        }

        # 添加其他元数据
        for key, value in node.metadata.items():
            if key not in ["file_name", "chunk_id"]:
                metadata[key] = value

        # 创建LangChain Document
        lc_doc = LCDocument(
            page_content=node.text,
            metadata=metadata
        )
        lc_docs.append(lc_doc)

    return lc_docs


def llamaindex_retrieve_with_scores(
    query: str,
    top_k: int = 5,
    index: Optional[VectorStoreIndex] = None
) -> List[NodeWithScore]:
    """
    使用LlamaIndex检索，返回带分数的Node列表

    Args:
        query: 查询文本
        top_k: 返回最相似的K个结果
        index: VectorStoreIndex实例（可选）

    Returns:
        NodeWithScore列表
    """
    # 创建或使用提供的索引
    if index is None:
        index = create_llamaindex_index()
        if index is None:
            return []

    # 创建检索器
    retriever = index.as_retriever(similarity_top_k=top_k)

    # 执行检索
    nodes = retriever.retrieve(query)

    return nodes


def format_retrieved_docs(docs: List[LCDocument]) -> str:
    """
    格式化检索到的文档为文本

    Args:
        docs: LangChain Document列表

    Returns:
        格式化的文本
    """
    if not docs:
        return "未检索到相关文档"

    formatted_parts = []
    for i, doc in enumerate(docs, 1):
        score = doc.metadata.get('score', 0)
        file_name = doc.metadata.get('file_name', '未知')
        content = doc.page_content

        formatted_parts.append(
            f"[文档 {i}] 来源: {file_name} | 相似度: {score}\n"
            f"{content}\n"
        )

    return "\n".join(formatted_parts)


def get_retriever_stats() -> Dict[str, Any]:
    """
    获取检索器统计信息

    Returns:
        统计信息字典
    """
    from rag.elasticsearch_store import get_elasticsearch_store

    es_store = get_elasticsearch_store()
    stats = es_store.get_index_stats()

    return {
        "index_name": es_store.index_name,
        "total_docs": stats.get("total_docs", 0),
        "index_exists": es_store.index_exists(),
        "llamaindex_available": create_llamaindex_index() is not None
    }


if __name__ == "__main__":
    """测试代码"""
    print("=== 测试LlamaIndex检索器 ===\n")

    try:
        # 测试1：检查索引
        print("测试1：检查索引状态")
        stats = get_retriever_stats()
        print(f"✅ 索引名称: {stats['index_name']}")
        print(f"✅ 文档总数: {stats['total_docs']}")
        print(f"✅ 索引存在: {stats['index_exists']}")
        print(f"✅ LlamaIndex可用: {stats['llamaindex_available']}\n")

        if not stats['index_exists']:
            print("⚠️ Elasticsearch索引不存在，请先运行文档索引")
            exit(1)

        # 测试2：创建索引
        print("测试2：创建LlamaIndex")
        index = create_llamaindex_index()
        if index is None:
            print("❌ 无法创建索引")
            exit(1)
        print("✅ LlamaIndex创建成功\n")

        # 测试3：执行检索
        print("测试3：执行检索")
        test_query = "雇主责任险的保障范围是什么？"
        print(f"查询: {test_query}\n")

        docs = llamaindex_retrieve(test_query, top_k=3)

        print(f"✅ 检索到 {len(docs)} 个文档\n")

        if docs:
            print("检索结果:")
            for i, doc in enumerate(docs, 1):
                score = doc.metadata.get('score', 0)
                file_name = doc.metadata.get('file_name', '未知')
                preview = doc.page_content[:150].replace('\n', ' ')

                print(f"\n{i}. [相似度: {score:.4f}] 来源: {file_name}")
                print(f"   {preview}...")

            # 测试4：格式化文档
            print("\n" + "="*60)
            print("测试4：格式化文档")
            formatted = format_retrieved_docs(docs[:1])  # 只格式化第一个
            print(formatted[:500] + "...")

        print("\n✅ 所有测试通过")

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
