"""
Embedding 模块 - DashScope Embedding 配置

使用 DashScope text-embedding-v4 模型进行文本向量化
向量维度: 1024
"""
from typing import List, Any
from config.settings import get_settings
from config.constants import ErrorMessage

try:
    from llama_index.embeddings.dashscope import (
        DashScopeEmbedding,
        DashScopeTextEmbeddingModels,
    )
    from llama_index.core import Settings
except ImportError as e:
    raise ImportError(
        f"无法导入 LlamaIndex Embedding 模块: {e}\n"
        "请确保已安装: pip install llama-index-embeddings-dashscope"
    )


def get_embedding_model():
    """
    获取配置好的 DashScope Embedding 模型

    Returns:
        DashScopeEmbedding: 配置好的 embedding 模型实例

    Raises:
        ValueError: 当 DASHSCOPE_API_KEY 未配置时
    """
    settings = get_settings()

    if not settings.dashscope_api_key or settings.dashscope_api_key.startswith("your_"):
        raise ValueError(ErrorMessage.MISSING_API_KEY)

    # 创建 DashScope Embedding 模型
    embed_model = DashScopeEmbedding(
        model_name=settings.embedding_model,  # text-embedding-v4
        api_key=settings.dashscope_api_key,
    )

    return embed_model


def setup_global_embedding():
    """
    配置 LlamaIndex 全局 Embedding 模型

    将 embedding 模型设置到 LlamaIndex 的全局配置中，
    这样所有需要 embedding 的操作都会使用这个模型。
    """
    settings = get_settings()

    embed_model = get_embedding_model()

    # 设置到 LlamaIndex 全局配置
    Settings.embed_model = embed_model

    return embed_model


def get_text_embedding_batch(texts: List[str]) -> List[List[float]]:
    """
    批量获取文本的 embedding 向量

    Args:
        texts: 文本列表

    Returns:
        List[List[float]]: embedding 向量列表，每个向量是 1024 维
    """
    embed_model = get_embedding_model()

    # 批量获取 embedding
    embeddings = embed_model.get_text_embedding_batch(texts)

    return embeddings


def get_text_embedding(text: str) -> List[float]:
    """
    获取单个文本的 embedding 向量

    Args:
        text: 输入文本

    Returns:
        List[float]: 1024 维的 embedding 向量
    """
    embed_model = get_embedding_model()

    embedding = embed_model.get_text_embedding(text)

    return embedding


class EmbeddingService:
    """
    Embedding 服务类

    封装 embedding 相关操作，提供批处理和缓存功能
    """

    def __init__(self):
        """初始化 Embedding 服务"""
        self.settings = get_settings()
        self._model = None

    @property
    def model(self) -> DashScopeEmbedding:
        """获取 embedding 模型（懒加载）"""
        if self._model is None:
            self._model = get_embedding_model()
        return self._model

    def embed_query(self, query: str) -> List[float]:
        """
        对查询文本进行 embedding

        Args:
            query: 查询文本

        Returns:
            List[float]: embedding 向量
        """
        return self.model.get_text_embedding(query)

    def embed_documents(self, documents: List[str]) -> List[List[float]]:
        """
        批量对文档进行 embedding

        Args:
            documents: 文档文本列表

        Returns:
            List[List[float]]: embedding 向量列表

        Note:
            会按照配置的批处理大小自动分批处理
        """
        batch_size = self.settings.embedding_batch_size
        all_embeddings = []

        # 分批处理
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            embeddings = self.model.get_text_embedding_batch(batch)
            all_embeddings.extend(embeddings)

        return all_embeddings

    def get_embedding_dimension(self) -> int:
        """
        获取 embedding 向量的维度

        Returns:
            int: 向量维度（1024）
        """
        return self.settings.embedding_dims


# 全局 embedding 服务实例
_embedding_service: EmbeddingService = None


def get_embedding_service() -> EmbeddingService:
    """
    获取全局 Embedding 服务单例

    Returns:
        EmbeddingService: embedding 服务实例
    """
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service


# 便捷函数
def embed_text(text: str) -> List[float]:
    """便捷函数：对单个文本进行 embedding"""
    return get_embedding_service().embed_query(text)


def embed_texts(texts: List[str]) -> List[List[float]]:
    """便捷函数：批量对文本进行 embedding"""
    return get_embedding_service().embed_documents(texts)
