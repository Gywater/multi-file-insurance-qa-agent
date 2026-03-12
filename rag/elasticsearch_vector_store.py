"""
Elasticsearch向量存储 - LlamaIndex适配器

连接现有ElasticsearchStore和LlamaIndex VectorStore接口
实现LlamaIndex的VectorStore抽象，使其可以与Elasticsearch交互
"""
from typing import List, Dict, Any, Optional, Union
import numpy as np

try:
    from llama_index.core.vector_stores.types import (
        VectorStore,
        VectorStoreQuery,
        VectorStoreQueryResult,
    )
    from llama_index.core.schema import TextNode, BaseNode
    from llama_index.core.bridge.pydantic import Field
except ImportError as e:
    raise ImportError(
        f"无法导入LlamaIndex模块: {e}\n"
        "请确保已安装: pip install llama-index-core"
    )

from rag.elasticsearch_store import get_elasticsearch_store
from rag.embeddings import get_embedding_model
from config.settings import get_settings
from utils.logger import setup_logging, log

logger = setup_logging()


class ElasticsearchVectorStore(VectorStore):
    """
    LlamaIndex VectorStore接口的Elasticsearch实现

    这个适配器将LlamaIndex的向量存储接口连接到现有的ElasticsearchStore

    特性:
    - 支持添加文档节点
    - 支持向量相似度检索
    - 支持删除文档
    - 与现有ElasticsearchStore完全兼容
    """

    stores_text: bool = True
    is_embedding_query: bool = True

    def __init__(self, es_store=None):
        """
        初始化Elasticsearch向量存储

        Args:
            es_store: ElasticsearchStore实例（可选，默认使用全局单例）
        """
        super().__init__()
        self.es_store = es_store or get_elasticsearch_store()
        self.settings = get_settings()

        log(f"[LlamaIndex VectorStore] 初始化完成")
        log(f"[LlamaIndex VectorStore] 索引名称: {self.es_store.index_name}")

    @property
    def client(self):
        """获取Elasticsearch客户端"""
        return self.es_store.client

    def add(
        self,
        nodes: List[BaseNode]
    ) -> List[str]:
        """
        添加文档节点到向量存储

        Args:
            nodes: LlamaIndex节点列表

        Returns:
            节点ID列表
        """
        if not nodes:
            log(f"[LlamaIndex VectorStore] 没有需要添加的节点")
            return []

        log(f"[LlamaIndex VectorStore] 添加 {len(nodes)} 个节点")

        # 准备文档列表
        documents = []
        for node in nodes:
            # 确保节点有embedding
            if node.embedding is None:
                log(f"[LlamaIndex VectorStore] 警告: 节点 {node.node_id} 没有embedding，跳过")
                continue

            doc = {
                "id": node.node_id,
                "text": node.text,
                "embedding": node.embedding.tolist() if isinstance(node.embedding, np.ndarray) else node.embedding,
                "metadata": {
                    **node.metadata,
                    "node_id": node.node_id,
                }
            }
            documents.append(doc)

        # 批量添加到Elasticsearch
        added_count = self.es_store.add_documents(documents)

        log(f"[LlamaIndex VectorStore] 成功添加 {added_count}/{len(nodes)} 个节点")

        return [node.node_id for node in nodes if node.embedding is not None]

    def delete(self, ref_doc_id: str, **delete_kwargs) -> None:
        """
        删除指定引用文档的所有节点

        Args:
            ref_doc_id: 引用文档ID（通常是文件名）
            **delete_kwargs: 额外的删除参数
        """
        log(f"[LlamaIndex VectorStore] 删除文档: {ref_doc_id}")

        # 使用ElasticsearchStore的删除方法
        deleted_count = self.es_store.delete_by_source(ref_doc_id)

        log(f"[LlamaIndex VectorStore] 删除了 {deleted_count} 个节点")

    def query(
        self,
        query: VectorStoreQuery,
        **kwargs: Any
    ) -> VectorStoreQueryResult:
        """
        向量相似度检索

        Args:
            query: 向量存储查询对象
            **kwargs: 额外的查询参数

        Returns:
            VectorStoreQueryResult 检索结果
        """
        # 获取查询向量
        query_vector = query.query_embedding
        if query_vector is None:
            raise ValueError("查询向量不能为空")

        # 转换为列表（如果是numpy数组）
        if isinstance(query_vector, np.ndarray):
            query_vector = query_vector.tolist()

        # 执行检索
        top_k = query.similarity_top_k
        log(f"[LlamaIndex VectorStore] 检索 top_k={top_k}")

        results = self.es_store.search(
            query_vector=query_vector,
            top_k=top_k,
            min_score=0.0  # 不过滤，让LlamaIndex自己决定
        )

        # 解析结果
        nodes = []
        similarities = []
        ids = []

        for result in results:
            # 创建TextNode
            node = TextNode(
                text=result["text"],
                metadata={
                    **result["metadata"],
                    "score": result["score"],
                }
            )
            nodes.append(node)
            similarities.append(result["score"])
            ids.append(result["metadata"].get("chunk_id", result["metadata"].get("node_id")))

        log(f"[LlamaIndex VectorStore] 检索到 {len(nodes)} 个结果")

        return VectorStoreQueryResult(
            nodes=nodes,
            similarities=similarities,
            ids=ids
        )

    def persist(self, persist_path: str, fs_id: Optional[str] = None) -> None:
        """
        持久化向量存储（LlamaIndex接口要求）

        Note: Elasticsearch自动持久化，此方法为空实现

        Args:
            persist_path: 持久化路径（忽略）
            fs_id: 文件系统ID（忽略）
        """
        log(f"[LlamaIndex VectorStore] Elasticsearch自动持久化，无需手动persist")

    @staticmethod
    def from_persist_path(persist_path: str, fs_id: Optional[str] = None) -> "ElasticsearchVectorStore":
        """
        从持久化路径加载（LlamaIndex接口要求）

        Note: Elasticsearch自动持久化，此方法返回新实例

        Args:
            persist_path: 持久化路径（忽略）
            fs_id: 文件系统ID（忽略）

        Returns:
            ElasticsearchVectorStore实例
        """
        return ElasticsearchVectorStore()

    def index_exists(self) -> bool:
        """
        检查索引是否存在

        Returns:
            bool: 索引是否存在
        """
        return self.es_store.index_exists()

    def create_index(self, force: bool = False) -> bool:
        """
        创建索引

        Args:
            force: 是否强制重建

        Returns:
            bool: 是否创建成功
        """
        return self.es_store.create_index(force=force)


def create_elasticsearch_vector_store() -> ElasticsearchVectorStore:
    """
    创建Elasticsearch向量存储实例

    Returns:
        ElasticsearchVectorStore实例
    """
    return ElasticsearchVectorStore()


if __name__ == "__main__":
    """测试代码"""
    print("=== 测试Elasticsearch向量存储适配器 ===\n")

    try:
        # 创建向量存储
        vector_store = create_elasticsearch_vector_store()
        print(f"✅ 向量存储创建成功")

        # 检查索引
        if vector_store.index_exists():
            print(f"✅ 索引已存在: {vector_store.es_store.index_name}")
        else:
            print(f"⚠️ 索引不存在，需要先创建")

        # 测试查询（如果有索引）
        if vector_store.index_exists():
            from rag.embeddings import embed_text

            test_query = "雇主责任险"
            query_embedding = embed_text(test_query)

            from llama_index.core.vector_stores.types import VectorStoreQuery

            query = VectorStoreQuery(
                query_embedding=query_embedding,
                similarity_top_k=3
            )

            result = vector_store.query(query)

            print(f"\n✅ 测试查询成功")
            print(f"   查询: {test_query}")
            print(f"   结果数: {len(result.nodes)}")

            if result.nodes:
                print(f"\n   前3个结果:")
                for i, node in enumerate(result.nodes[:3], 1):
                    preview = node.text[:100].replace('\n', ' ')
                    print(f"   {i}. [{result.similarities[i-1]:.4f}] {preview}...")

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
