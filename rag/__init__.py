"""
RAG检索模块

提供统一的检索接口，同时支持：
- 原有的Elasticsearch直接检索（向后兼容）
- 新增的LlamaIndex封装检索（推荐使用）
"""

# ============================================================
# 核心存储
# ============================================================
from rag.elasticsearch_store import (
    get_elasticsearch_store,
    ElasticsearchStore
)

# ============================================================
# LlamaIndex接口（新增）
# ============================================================
from rag.llamaindex_config import (
    setup_llamaindex,
    get_global_llm,
    get_global_embedding
)

from rag.elasticsearch_vector_store import (
    ElasticsearchVectorStore,
    create_elasticsearch_vector_store
)

from rag.llamaindex_retriever import (
    create_llamaindex_index,
    llamaindex_retrieve,
    llamaindex_retrieve_with_scores,
    format_retrieved_docs,
    get_retriever_stats
)

# ============================================================
# 向后兼容：原有接口
# ============================================================
from rag.retriever import (
    retrieve_documents,
    format_retrieved_docs as legacy_format_retrieved_docs
)

# ============================================================
# 导出列表
# ============================================================
__all__ = [
    # 核心存储
    "get_elasticsearch_store",
    "ElasticsearchStore",

    # LlamaIndex接口（推荐使用）
    "setup_llamaindex",
    "get_global_llm",
    "get_global_embedding",
    "create_elasticsearch_vector_store",
    "ElasticsearchVectorStore",
    "create_llamaindex_index",
    "llamaindex_retrieve",
    "llamaindex_retrieve_with_scores",
    "format_retrieved_docs",
    "get_retriever_stats",

    # 向后兼容（保留原有接口）
    "retrieve_documents",
    "legacy_format_retrieved_docs",
]
