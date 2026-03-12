"""
RAG 检索工具

集成阶段 1 的 RAG 检索系统
"""
from typing import List, Dict, Any, Optional
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field

from rag.retriever import retrieve_documents, format_retrieved_docs
from utils.logger import setup_logging, log

logger = setup_logging()


class RetrievalInput(BaseModel):
    """检索工具输入参数"""
    query: str = Field(description="检索查询语句，例如：雇主责任险的保障范围是什么？")
    top_k: int = Field(default=3, description="返回结果数量，默认3个")


class RetrievalTool:
    """
    RAG 检索工具

    从保险文档库中检索相关信息
    """

    def __init__(self):
        """初始化检索工具"""
        self.name = "retrieval_tool"
        self.description = """
        从保险文档库中检索相关信息。
        使用场景：用户询问保险产品相关问题、需要查询保障范围、理赔流程、产品条款等。
        输入：查询语句
        输出：检索到的相关文档列表
        """

    def retrieve(self, query: str, top_k: int = 3) -> str:
        """
        执行检索

        Args:
            query: 检索查询
            top_k: 返回结果数量

        Returns:
            格式化的检索结果
        """
        try:
            log(f"[检索工具] 查询: {query}, top_k: {top_k}")

            # 执行检索
            docs = retrieve_documents(query, top_k=top_k)

            if not docs:
                log("[检索工具] 未找到相关文档")
                return "未找到相关文档。"

            # 格式化结果
            formatted = format_retrieved_docs(docs)
            log(f"[检索工具] 找到 {len(docs)} 个相关文档")

            return formatted

        except Exception as e:
            log(f"[检索工具] 检索失败: {e}")
            return f"检索失败: {str(e)}"

    def as_tool(self) -> StructuredTool:
        """
        转换为 LangChain 工具

        Returns:
            LangChain StructuredTool 实例
        """
        return StructuredTool.from_function(
            func=self.retrieve,
            name=self.name,
            description=self.description,
            args_schema=RetrievalInput
        )


def get_retrieval_tool() -> RetrievalTool:
    """
    获取检索工具实例

    Returns:
        RetrievalTool 实例
    """
    return RetrievalTool()
