"""
Agent 工厂

创建和管理 Agent 实例
"""
from typing import Dict, Any, Optional
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

from config.settings import get_settings
from prompt.prompt_manager import get_prompt_manager
from agents.reactive_agent import ReactiveAgent
from agents.coordinator import Coordinator
from agents.deliberative_agent import DeliberativeAgent
from memory.conversation_memory import get_conversation_memory
from utils.logger import setup_logging, log

logger = setup_logging()


class AgentFactory:
    """
    Agent 工厂

    负责任务评估和路由：
    1. 使用协调层评估任务
    2. 根据评估结果路由到合适的处理层
    3. 返回统一的响应格式
    """

    def __init__(self, llm=None):
        """
        初始化 Agent 工厂

        Args:
            llm: LangChain LLM 实例
        """
        self.settings = get_settings()
        self.prompt_manager = get_prompt_manager()

        # 初始化三层 Agent
        self.coordinator = Coordinator(llm=llm)
        self.reactive_agent = ReactiveAgent(llm=llm)
        self.deliberative_agent = DeliberativeAgent(llm=llm)

        self.llm = llm

    def process(
        self,
        query: str,
        session_id: str = "default"
    ) -> Dict[str, Any]:
        """
        处理用户查询

        Args:
            query: 用户查询
            session_id: 会话ID

        Returns:
            处理结果
        """
        log(f"[Agent工厂] 处理查询: {query}")

        try:
            # 1. 获取对话记忆上下文
            memory = get_conversation_memory(session_id)
            memory_context = memory.get_memory_context()

            # 2. 协调层评估任务
            evaluation = self.coordinator.evaluate_task(
                query=query,
                context=memory_context
            )

            log(f"[Agent工厂] 任务评估: {evaluation}")

            # 3. 根据评估结果路由
            strategy = evaluation.get("strategy", "reactive")

            if strategy == "reactive":
                # 快速响应层
                result = self.reactive_agent.process(
                    query=query,
                    session_id=session_id,
                    context={"evaluation": evaluation}
                )

            else:  # deliberative
                # 深思层
                result = self.deliberative_agent.process(
                    query=query,
                    session_id=session_id,
                    context={"evaluation": evaluation}
                )

            # 添加元数据
            result["session_id"] = session_id
            result["evaluation"] = evaluation
            result["turn_count"] = memory.get_turn_count()

            return result

        except Exception as e:
            log(f"[Agent工厂] 处理失败: {e}")
            import traceback
            traceback.print_exc()

            return {
                "answer": f"抱歉，处理您的问题时出错：{str(e)}",
                "error": str(e),
                "session_id": session_id
            }

    def chat(
        self,
        message: str,
        session_id: str = "default",
        history: Optional[list] = None
    ) -> str:
        """
        简化的聊天接口

        Args:
            message: 用户消息
            session_id: 会话ID
            history: 历史消息（可选）

        Returns:
            回复文本
        """
        result = self.process(message, session_id)
        return result.get("answer", "抱歉，我无法处理您的问题。")

    def reset_session(self, session_id: str = "default"):
        """
        重置会话

        Args:
            session_id: 会话ID
        """
        memory = get_conversation_memory(session_id)
        memory.clear()
        log(f"[Agent工厂] 会话已重置: {session_id}")

    def get_session_info(self, session_id: str = "default") -> Dict[str, Any]:
        """
        获取会话信息

        Args:
            session_id: 会话ID

        Returns:
            会话信息
        """
        memory = get_conversation_memory(session_id)
        turns = memory.get_all_turns()

        return {
            "session_id": session_id,
            "turn_count": len(turns),
            "summaries": len(memory.summaries),
            "recent_turns": [
                {
                    "user_input": turn.user_input,
                    "timestamp": turn.timestamp
                }
                for turn in turns[-5:]
            ]
        }


# 全局 Agent 工厂实例
_agent_factory: Optional[AgentFactory] = None


def get_agent_factory(llm=None) -> AgentFactory:
    """
    获取 Agent 工厂实例

    Args:
        llm: LangChain LLM 实例

    Returns:
        AgentFactory 实例
    """
    global _agent_factory

    if _agent_factory is None:
        _agent_factory = AgentFactory(llm=llm)

    return _agent_factory
