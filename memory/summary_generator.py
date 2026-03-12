"""
对话摘要生成器

使用 LLM 生成对话摘要
"""
import json
from typing import List, Dict, Any, Optional
from datetime import datetime

from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate

from config.settings import get_settings
from prompt.prompt_manager import get_prompt_manager
from utils.logger import setup_logging, log

logger = setup_logging()


class SummaryGenerator:
    """
    对话摘要生成器

    使用 LLM 生成结构化的对话摘要
    """

    def __init__(self, llm=None):
        """
        初始化摘要生成器

        Args:
            llm: LangChain LLM 实例
        """
        self.settings = get_settings()
        self.prompt_manager = get_prompt_manager()
        self.llm = llm

    def generate_summary(
        self,
        conversation_history: str,
        current_summary: Optional[str] = None
    ) -> str:
        """
        生成对话摘要

        Args:
            conversation_history: 对话历史文本
            current_summary: 当前摘要（用于增量更新）

        Returns:
            生成的摘要文本
        """
        if not self.llm:
            log("[摘要生成] LLM 未初始化，返回空摘要")
            return ""

        try:
            # 获取摘要提示词
            summary_prompt = self.prompt_manager.get_memory_summary_prompt(
                conversation_history=conversation_history
            )

            # 创建消息
            messages = [
                SystemMessage(content=summary_prompt),
                HumanMessage(content="请生成上述对话的摘要。")
            ]

            # 调用 LLM
            response = self.llm.invoke(messages)

            summary = response.content
            log(f"[摘要生成] 成功生成摘要，长度: {len(summary)} 字符")

            return summary

        except Exception as e:
            log(f"[摘要生成] 失败: {e}")
            return ""

    def generate_incremental_summary(
        self,
        new_turns: List[Dict[str, str]],
        previous_summary: str
    ) -> str:
        """
        生成增量摘要（在原有摘要基础上更新）

        Args:
            new_turns: 新的对话轮次列表
            previous_summary: 之前的摘要

        Returns:
            更新后的摘要
        """
        if not self.llm:
            return previous_summary

        try:
            # 格式化新对话
            new_conversation = self._format_turns(new_turns)

            # 构建增量摘要提示词
            prompt = f"""
# 任务说明
你需要在原有对话摘要的基础上，融入新的对话内容，生成更新后的摘要。

# 原有摘要
{previous_summary}

# 新的对话（最近几轮）
{new_conversation}

# 要求
1. 保留原有摘要中的重要信息
2. 融入新的对话内容
3. 更新用户的关注点和意向
4. 保持摘要的结构和格式
5. 删除已过时或不相关的信息

请生成更新后的摘要：
"""

            messages = [
                SystemMessage(content=prompt),
                HumanMessage(content="请生成更新后的摘要。")
            ]

            response = self.llm.invoke(messages)

            summary = response.content
            log(f"[摘要生成] 成功生成增量摘要")

            return summary

        except Exception as e:
            log(f"[摘要生成] 增量摘要失败: {e}")
            return previous_summary

    def summarize_early_conversation(
        self,
        turns: List[Dict[str, str]]
    ) -> str:
        """
        摘要早期对话（用于中期记忆）

        Args:
            turns: 早期的对话轮次

        Returns:
            摘要文本
        """
        conversation_text = self._format_turns(turns)
        return self.generate_summary(conversation_text)

    def _format_turns(self, turns: List[Dict[str, str]]) -> str:
        """格式化对话轮次为文本"""
        lines = []
        for turn in turns:
            if isinstance(turn, dict):
                user_input = turn.get("user_input", "")
                assistant_response = turn.get("assistant_response", "")
            else:
                # 假设是 ConversationTurn 对象
                user_input = turn.user_input
                assistant_response = turn.assistant_response

            lines.append(f"用户: {user_input}")
            lines.append(f"助手: {assistant_response}")
            lines.append("")

        return "\n".join(lines)


# 全局摘要生成器
_summary_generator: Optional[SummaryGenerator] = None


def get_summary_generator(llm=None) -> SummaryGenerator:
    """
    获取摘要生成器实例

    Args:
        llm: LangChain LLM 实例

    Returns:
        SummaryGenerator 实例
    """
    global _summary_generator

    if _summary_generator is None:
        _summary_generator = SummaryGenerator(llm=llm)

    return _summary_generator
