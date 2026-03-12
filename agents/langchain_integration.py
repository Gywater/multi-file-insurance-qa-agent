"""
LangChain 集成模块

创建 LangChain LLM 实例和完整的处理链
"""
import os
from typing import Optional, Dict, Any, List
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# LangChain-DashScope 集成
try:
    from langchain_community.chat_models.tongyi import ChatTongyi
except ImportError:
    ChatTongyi = None

# DashScope 原生 SDK（可选）
try:
    from dashscope import ChatMessage
except ImportError:
    ChatMessage = None

try:
    from dashscope.chat import Chat
except ImportError:
    Chat = None

from config.settings import get_settings
from prompt.prompt_manager import get_prompt_manager
from utils.logger import setup_logging, log

logger = setup_logging()


def create_llm(model: Optional[str] = None, temperature: float = 0.7):
    """
    创建 LangChain LLM 实例

    Args:
        model: 模型名称
        temperature: 温度参数

    Returns:
        LangChain LLM 实例
    """
    settings = get_settings()

    if model is None:
        model = settings.llm_model

    log(f"[LLM] 初始化模型: {model}")

    try:
        # 使用 DashScope 的 qwen-plus
        llm = ChatTongyi(
            model=model,
            temperature=temperature,
            dashscope_api_key=settings.dashscope_api_key,
            request_timeout=60,  # 60秒超时
            max_retries=2  # 最多重试2次
        )

        log(f"[LLM] 模型初始化成功")

        return llm

    except Exception as e:
        log(f"[LLM] 初始化失败: {e}")
        raise


def create_rag_chain(llm):
    """
    创建 RAG 检索链

    Args:
        llm: LangChain LLM 实例

    Returns:
        LangChain Chain
    """
    from prompt.prompt_manager import get_prompt_manager
    from rag.retriever import retrieve_documents, format_retrieved_docs

    prompt_manager = get_prompt_manager()

    # 定义提示词模板
    prompt_template = ChatPromptTemplate.from_template(
        prompt_manager.get_template("rag_retrieval")["template"]
    )

    # 创建链
    chain = (
        {
            "query": lambda x: x["query"],
            "retrieved_docs": lambda x: retrieve_documents(x["query"], top_k=3)
        }
        | prompt_template
        | llm
        | StrOutputParser()
    )

    return chain


def create_conversation_chain(llm):
    """
    创建对话链（带记忆）

    Args:
        llm: LangChain LLM 实例

    Returns:
        LangChain Chain
    """
    from prompt.prompt_manager import get_prompt_manager
    from memory.conversation_memory import get_conversation_memory

    prompt_manager = get_prompt_manager()

    # 定义提示词模板
    system_prompt = prompt_manager.get_system_prompt()

    # 创建链（简化版）
    # 实际应用中可以使用 ConversationBufferMemory 等
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}")
    ])

    chain = prompt | llm | StrOutputParser()

    return chain


class AgentChain:
    """
    Agent 处理链

    整合三层 Agent 架构
    """

    def __init__(self, llm=None):
        """
        初始化 Agent 链

        Args:
            llm: LangChain LLM 实例
        """
        self.settings = get_settings()
        self.prompt_manager = get_prompt_manager()

        # 创建 LLM
        if llm is None:
            llm = create_llm()

        self.llm = llm

        # 初始化 Agent 工厂
        from agents.agent_factory import get_agent_factory
        self.agent_factory = get_agent_factory(llm=llm)

        log("[Agent链] 初始化完成")

    def invoke(self, query: str, session_id: str = "default") -> Dict[str, Any]:
        """
        调用 Agent 处理查询

        Args:
            query: 用户查询
            session_id: 会话ID

        Returns:
            处理结果
        """
        return self.agent_factory.process(query, session_id)

    def chat(self, message: str, session_id: str = "default") -> str:
        """
        简化的聊天接口

        Args:
            message: 用户消息
            session_id: 会话ID

        Returns:
            回复文本
        """
        return self.agent_factory.chat(message, session_id)

    def stream(self, query: str, session_id: str = "default"):
        """
        流式输出接口

        Args:
            query: 用户查询
            session_id: 会话ID

        Yields:
            响应片段
        """
        # 简化实现：实际应该使用真正的流式输出
        result = self.invoke(query, session_id)
        answer = result.get("answer", "")

        # 模拟流式输出
        words = answer.split()
        for i, word in enumerate(words):
            if i > 0:
                yield " "
            yield word

    def reset(self, session_id: str = "default"):
        """
        重置会话

        Args:
            session_id: 会话ID
        """
        self.agent_factory.reset_session(session_id)

    def get_session_info(self, session_id: str = "default") -> Dict[str, Any]:
        """
        获取会话信息

        Args:
            session_id: 会话ID

        Returns:
            会话信息
        """
        return self.agent_factory.get_session_info(session_id)


def create_agent_chain(llm=None) -> AgentChain:
    """
    创建 Agent 链

    Args:
        llm: LangChain LLM 实例

    Returns:
        AgentChain 实例
    """
    return AgentChain(llm=llm)
