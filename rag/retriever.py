"""
检索器模块 - LlamaIndex 到 LangChain 的桥接

实现语义检索，并将 LlamaIndex Node 转换为 LangChain Document 格式
"""
from typing import List, Any, Optional
from langchain_core.documents import Document as LCDocument

from config.settings import get_settings
from rag.embeddings import get_embedding_service
from rag.elasticsearch_store import ElasticsearchStore


class HybridRetriever:
    """
    混合检索器

    结合 Elasticsearch 的向量检索和关键词检索
    将结果转换为 LangChain Document 格式
    """

    def __init__(self):
        """初始化检索器"""
        self.settings = get_settings()
        self.embedding_service = get_embedding_service()
        self.es_store = ElasticsearchStore()

    def retrieve(self, query: str, top_k: int = None) -> List[LCDocument]:
        """
        执行检索

        Args:
            query: 查询文本
            top_k: 返回结果数量（默认从配置读取）

        Returns:
            List[LCDocument]: LangChain Document 列表
        """
        top_k = top_k or self.settings.retrieval_top_k

        print(f"[检索] 查询: {query}")
        print(f"[检索] top_k: {top_k}")

        # 1. 将查询文本转换为向量
        query_vector = self.embedding_service.embed_query(query)

        # 2. 执行向量检索
        search_results = self.es_store.search(
            query_vector=query_vector,
            top_k=top_k,
            min_score=self.settings.retrieval_similarity_threshold
        )

        # 3. 转换为 LangChain Document 格式
        lc_docs = self._convert_to_langchain_docs(search_results)

        print(f"[检索] 检索到 {len(lc_docs)} 个相关文档")

        return lc_docs

    def _convert_to_langchain_docs(self,
                                  search_results: List[dict]) -> List[LCDocument]:
        """
        将 Elasticsearch 检索结果转换为 LangChain Document

        Args:
            search_results: ES 检索结果列表

        Returns:
            List[LCDocument]: LangChain Document 列表
        """
        lc_docs = []

        for result in search_results:
            # 提取文本和元数据
            text = result.get("text", "")
            metadata = result.get("metadata", {})
            score = result.get("score", 0.0)

            # 添加相似度得分到元数据
            metadata["score"] = round(score, 4)

            # 创建 LangChain Document
            lc_doc = LCDocument(
                page_content=text,
                metadata=metadata
            )
            lc_docs.append(lc_doc)

        return lc_docs

    def retrieve_with_sources(self, query: str, top_k: int = None) -> List[LCDocument]:
        """
        执行检索并返回来源信息

        Args:
            query: 查询文本
            top_k: 返回结果数量

        Returns:
            List[LCDocument]: LangChain Document 列表（包含来源信息）
        """
        docs = self.retrieve(query, top_k)

        # 打印来源信息
        print("[检索] 文档来源:")
        for i, doc in enumerate(docs, 1):
            file_name = doc.metadata.get("file_name", "未知")
            score = doc.metadata.get("score", 0.0)
            chunk_index = doc.metadata.get("chunk_index", 0)
            print(f"  {i}. {file_name} (chunk: {chunk_index}, 相似度: {score})")

        return docs


class DocumentRetriever:
    """
    文档检索器（简化版）

    提供基础的文档检索功能
    """

    def __init__(self):
        """初始化文档检索器"""
        self.settings = get_settings()
        self.embedding_service = get_embedding_service()
        self.es_store = ElasticsearchStore()

    def search(self, query: str, top_k: int = 5) -> List[dict]:
        """
        简单搜索

        Args:
            query: 查询文本
            top_k: 返回结果数量

        Returns:
            List[dict]: 检索结果列表
        """
        # 获取查询向量
        query_vector = self.embedding_service.embed_query(query)

        # 执行搜索
        results = self.es_store.search(
            query_vector=query_vector,
            top_k=top_k,
            min_score=self.settings.retrieval_similarity_threshold
        )

        return results


# 全局检索器实例
_retriever: Optional[HybridRetriever] = None


def get_retriever() -> HybridRetriever:
    """
    获取全局检索器单例

    Returns:
        HybridRetriever: 检索器实例
    """
    global _retriever
    if _retriever is None:
        _retriever = HybridRetriever()
    return _retriever


# 便捷函数
def retrieve_documents(query: str, top_k: int = None) -> List[LCDocument]:
    """
    便捷函数：检索文档

    Args:
        query: 查询文本
        top_k: 返回结果数量

    Returns:
        List[LCDocument]: LangChain Document 列表
    """
    return get_retriever().retrieve(query, top_k)


def format_retrieved_docs(docs: List[LCDocument]) -> str:
    """
    格式化检索结果为字符串

    Args:
        docs: LangChain Document 列表

    Returns:
        str: 格式化后的字符串
    """
    if not docs:
        return "未找到相关文档"

    output = []
    output.append(f"找到 {len(docs)} 个相关文档：\n")

    for i, doc in enumerate(docs, 1):
        file_name = doc.metadata.get("file_name", "未知")
        score = doc.metadata.get("score", 0.0)
        chunk_index = doc.metadata.get("chunk_index", 0)

        output.append(f"--- 文档 {i} ---")
        output.append(f"来源: {file_name}")
        output.append(f"块索引: {chunk_index}")
        output.append(f"相似度: {score}")
        output.append(f"内容预览: {doc.page_content[:200]}...")
        output.append("")

    return "\n".join(output)
