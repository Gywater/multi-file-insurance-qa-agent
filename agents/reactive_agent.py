"""
快速响应层 Agent

处理简单的问答任务，直接给出答案
"""
from typing import Dict, Any, Optional, List
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate

from config.settings import get_settings
from prompt.prompt_manager import get_prompt_manager
from agents.tools.retrieval_tool import get_retrieval_tool
from memory.conversation_memory import get_conversation_memory
from utils.logger import setup_logging, log

logger = setup_logging()


class ReactiveAgent:
    """
    快速响应层 Agent

    处理简单的问答任务：
    - 单一明确的问答
    - 基于常识或简单检索
    - 不需要多步推理
    - 快速响应（< 3 秒）
    """

    def __init__(self, llm=None):
        """
        初始化快速响应层

        Args:
            llm: LangChain LLM 实例
        """
        self.settings = get_settings()
        self.prompt_manager = get_prompt_manager()
        self.llm = llm
        self.retrieval_tool = get_retrieval_tool()

    def can_handle(self, query: str, context: Optional[Dict[str, Any]] = None) -> bool:
        """
        判断是否能处理此查询

        Args:
            query: 用户查询
            context: 上下文信息

        Returns:
            是否能处理
        """
        # 简单查询的特征：
        # 1. 单一问题
        # 2. 不涉及对比或分析
        # 3. 不需要多个步骤
        # 4. 不需要生成方案或报告

        query_lower = query.lower()

        # 简单问题关键词
        simple_keywords = [
            "是什么", "什么是", "有哪些", "包括", "包含",
            "怎么", "如何", "流程", "步骤", "材料", "需要",
            "多少钱", "价格", "费用", "保费"
        ]

        # 复杂问题关键词
        complex_keywords = [
            "对比", "区别", "差异", "比较", "哪个好",
            "方案", "设计", "规划", "配置",
            "公司", "人", "行业", "预算", "成本",
            "发送", "生成", "报告", "邮件"
        ]

        # 检查是否包含复杂关键词
        for keyword in complex_keywords:
            if keyword in query:
                return False

        # 检查是否包含简单关键词
        for keyword in simple_keywords:
            if keyword in query:
                return True

        # 默认可以尝试处理
        return True

    def process(
        self,
        query: str,
        session_id: str = "default",
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        处理查询

        Args:
            query: 用户查询
            session_id: 会话ID
            context: 上下文信息

        Returns:
            处理结果
        """
        try:
            log(f"[快速响应层] 处理查询: {query}")

            # 获取对话记忆
            memory = get_conversation_memory(session_id)

            # 执行检索
            log(f"[快速响应层] 开始检索...")
            retrieved_docs = self.retrieval_tool.retrieve(query, top_k=3)
            log(f"[快速响应层] 检索完成，结果长度: {len(retrieved_docs)} 字符")

            # 获取系统提示词
            system_prompt = self.prompt_manager.get_system_prompt()

            # 获取 RAG 提示词
            rag_prompt = self.prompt_manager.get_rag_prompt(
                query=query,
                retrieved_docs=retrieved_docs
            )

            # 构建消息
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=rag_prompt)
            ]

            # 调用 LLM
            import time
            log(f"[快速响应层] 开始调用 LLM...")
            start_time = time.time()
            response = self.llm.invoke(messages)
            end_time = time.time()
            elapsed_time = end_time - start_time

            answer = response.content
            log(f"[快速响应层] LLM 调用完成，耗时: {elapsed_time:.2f}s，回答长度: {len(answer)} 字符")

            # 保存到对话记忆
            memory.add_turn(
                user_input=query,
                assistant_response=answer,
                metadata={"layer": "reactive"}
            )

            log(f"[快速响应层] 处理完成")

            return {
                "answer": answer,
                "layer": "reactive",
                "sources": ["retrieval_tool"],
                "confidence": "high",
                "processing_time": elapsed_time
            }

        except Exception as e:
            log(f"[快速响应层] 处理失败: {e}")
            import traceback
            traceback.print_exc()

            return {
                "answer": f"抱歉，处理您的问题时出错：{str(e)}",
                "layer": "reactive",
                "error": str(e)
            }
