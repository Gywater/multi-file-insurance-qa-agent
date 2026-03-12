"""
LlamaIndex配置模块

配置LlamaIndex的LLM和Embedding模型
参考：langchain-llamaindex-combined.py 第44-57行
"""
from typing import Optional, Tuple

try:
    from llama_index.core import Settings
    from llama_index.llms.dashscope import DashScope
    from llama_index.embeddings.dashscope import (
        DashScopeEmbedding,
        DashScopeTextEmbeddingModels,
    )
except ImportError as e:
    raise ImportError(
        f"无法导入LlamaIndex模块: {e}\n"
        "请确保已安装: pip install llama-index-core llama-index-llms-dashscope llama-index-embeddings-dashscope"
    )

from config.settings import get_settings
from utils.logger import setup_logging, log

logger = setup_logging()


def setup_llamaindex(
    model: Optional[str] = None,
    temperature: float = 0.1,
    embedding_model: Optional[str] = None
) -> Tuple[DashScope, DashScopeEmbedding]:
    """
    配置LlamaIndex的LLM和Embedding（全局设置）

    Args:
        model: LLM模型名称（默认从settings读取）
        temperature: 温度参数
        embedding_model: Embedding模型名称

    Returns:
        (llm, embed_model) LLM和Embedding模型元组

    示例:
        >>> llm, embed_model = setup_llamaindex()
        >>> # 使用全局Settings
        >>> from llama_index.core import Settings
        >>> Settings.llm == llm  # True
        >>> Settings.embed_model == embed_model  # True
    """
    settings = get_settings()

    # 确定模型名称
    if model is None:
        model = settings.llm_model

    if embedding_model is None:
        # 使用DashScope的text-embedding-v4模型
        embedding_model = "text-embedding-v4"

    log(f"[LlamaIndex] 初始化LLM: {model}")
    log(f"[LlamaIndex] 初始化Embedding: {embedding_model}")

    try:
        # 创建DashScope LLM
        llm = DashScope(
            model=model,
            api_key=settings.dashscope_api_key,
            temperature=temperature,
            top_p=0.8,
        )

        # 创建DashScope Embedding
        embed_model = DashScopeEmbedding(
            model_name=embedding_model,
            api_key=settings.dashscope_api_key,
        )

        # 设置为全局默认
        Settings.llm = llm
        Settings.embed_model = embed_model

        log(f"[LlamaIndex] LLM和Embedding初始化成功")
        log(f"[LlamaIndex] LLM模型: {llm.model_name}")
        log(f"[LlamaIndex] Embedding维度: {settings.embedding_dims}")

        return llm, embed_model

    except Exception as e:
        log(f"[LlamaIndex] 初始化失败: {e}")
        raise


def get_llamaindex_llm():
    """
    获取LlamaIndex的LLM实例（使用全局Settings）

    Returns:
        DashScope LLM实例
    """
    from llama_index.core import Settings

    if Settings.llm is None:
        # 如果未初始化，自动初始化
        setup_llamaindex()

    return Settings.llm


def get_llamaindex_embedding():
    """
    获取LlamaIndex的Embedding实例（使用全局Settings）

    Returns:
        DashScopeEmbedding实例
    """
    from llama_index.core import Settings

    if Settings.embed_model is None:
        # 如果未初始化，自动初始化
        setup_llamaindex()

    return Settings.embed_model


# 全局实例（懒加载）
_llm: Optional[DashScope] = None
_embed_model: Optional[DashScopeEmbedding] = None


def get_global_llm() -> DashScope:
    """
    获取全局LLM单例

    Returns:
        DashScope LLM实例
    """
    global _llm
    if _llm is None:
        _llm, _ = setup_llamaindex()
    return _llm


def get_global_embedding() -> DashScopeEmbedding:
    """
    获取全局Embedding单例

    Returns:
        DashScopeEmbedding实例
    """
    global _embed_model
    if _embed_model is None:
        _, _embed_model = setup_llamaindex()
    return _embed_model


if __name__ == "__main__":
    """测试代码"""
    print("=== 测试LlamaIndex配置 ===\n")

    try:
        # 测试初始化
        llm, embed_model = setup_llamaindex()
        print(f"\n✅ LLM初始化成功: {llm.model}")
        print(f"✅ Embedding初始化成功")

        # 测试全局Settings
        from llama_index.core import Settings
        print(f"\n✅ 全局Settings已设置")
        print(f"   - Settings.llm: {Settings.llm is not None}")
        print(f"   - Settings.embed_model: {Settings.embed_model is not None}")

        # 测试单例获取
        global_llm = get_global_llm()
        print(f"\n✅ 全局LLM单例: {global_llm is not None}")

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
