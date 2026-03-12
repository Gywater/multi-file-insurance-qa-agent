"""
对话记忆管理

实现多轮对话的上下文管理，包括：
- 短期记忆（1-5轮）：完整对话
- 中期记忆（6-15轮）：最近5轮 + 摘要
- 长期记忆（16+轮）：最近5轮 + 多层摘要
"""
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

from config.settings import get_settings
from utils.logger import setup_logging, log

logger = setup_logging()


class ConversationTurn:
    """单轮对话"""

    def __init__(
        self,
        user_input: str,
        assistant_response: str,
        metadata: Optional[Dict[str, Any]] = None,
        timestamp: Optional[str] = None
    ):
        """
        初始化对话轮次

        Args:
            user_input: 用户输入
            assistant_response: 助手回复
            metadata: 元数据（如使用的工具、检索的文档等）
            timestamp: 时间戳
        """
        self.user_input = user_input
        self.assistant_response = assistant_response
        self.metadata = metadata or {}
        self.timestamp = timestamp or datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "user_input": self.user_input,
            "assistant_response": self.assistant_response,
            "metadata": self.metadata,
            "timestamp": self.timestamp
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConversationTurn":
        """从字典创建"""
        return cls(
            user_input=data["user_input"],
            assistant_response=data["assistant_response"],
            metadata=data.get("metadata", {}),
            timestamp=data.get("timestamp")
        )


class ConversationMemory:
    """
    对话记忆管理器

    实现分层记忆策略：
    - 短期（1-5轮）：保留完整对话
    - 中期（6-15轮）：保留最近5轮 + 早期摘要
    - 长期（16+轮）：保留最近5轮 + 多层摘要
    """

    def __init__(self, session_id: str = "default"):
        """
        初始化对话记忆

        Args:
            session_id: 会话ID
        """
        self.settings = get_settings()
        self.session_id = session_id
        self.turns: List[ConversationTurn] = []
        self.summaries: List[str] = []  # 摘要历史（从旧到新）

        # 记忆策略阈值
        self.SHORT_TERM_LIMIT = 5  # 短期记忆上限
        self.MEDIUM_TERM_LIMIT = 15  # 中期记忆上限

        # 加载已有记忆
        self._load_memory()

    def add_turn(
        self,
        user_input: str,
        assistant_response: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        添加一轮对话

        Args:
            user_input: 用户输入
            assistant_response: 助手回复
            metadata: 元数据
        """
        turn = ConversationTurn(
            user_input=user_input,
            assistant_response=assistant_response,
            metadata=metadata
        )
        self.turns.append(turn)

        # 检查是否需要生成摘要
        self._check_and_summarize()

        # 保存到文件
        self._save_memory()

    def get_recent_turns(self, n: int = 5) -> List[ConversationTurn]:
        """
        获取最近 N 轮对话

        Args:
            n: 轮数

        Returns:
            最近的对话轮次列表
        """
        return self.turns[-n:]

    def get_conversation_text(self, n: Optional[int] = None) -> str:
        """
        获取对话文本

        Args:
            n: 获取最近N轮，None表示全部

        Returns:
            格式化的对话文本
        """
        turns = self.turns[-n:] if n else self.turns

        lines = []
        for i, turn in enumerate(turns, 1):
            lines.append(f"用户: {turn.user_input}")
            lines.append(f"助手: {turn.assistant_response}")
            if i < len(turns):
                lines.append("")  # 空行分隔

        return "\n".join(lines)

    def get_memory_context(self) -> Dict[str, Any]:
        """
        获取记忆上下文（用于Prompt）

        根据对话轮数，返回不同级别的记忆：
        - 短期（1-5轮）：完整对话
        - 中期（6-15轮）：最近5轮 + 早期摘要
        - 长期（16+轮）：最近5轮 + 多层摘要

        Returns:
            记忆上下文字典
        """
        total_turns = len(self.turns)

        if total_turns <= self.SHORT_TERM_LIMIT:
            # 短期记忆：返回完整对话
            return {
                "level": "short_term",
                "recent_conversation": self.get_conversation_text(),
                "conversation_summary": "",
                "total_turns": total_turns
            }

        elif total_turns <= self.MEDIUM_TERM_LIMIT:
            # 中期记忆：最近5轮 + 早期摘要
            recent_turns = self.get_recent_turns(5)
            early_summary = self.summaries[0] if self.summaries else ""

            return {
                "level": "medium_term",
                "recent_conversation": self._format_turns(recent_turns),
                "conversation_summary": early_summary,
                "total_turns": total_turns
            }

        else:
            # 长期记忆：最近5轮 + 最新摘要
            recent_turns = self.get_recent_turns(5)
            latest_summary = self.summaries[-1] if self.summaries else ""

            return {
                "level": "long_term",
                "recent_conversation": self._format_turns(recent_turns),
                "conversation_summary": latest_summary,
                "total_turns": total_turns
            }

    def get_all_turns(self) -> List[ConversationTurn]:
        """获取所有对话轮次"""
        return self.turns

    def get_turn_count(self) -> int:
        """获取对话轮数"""
        return len(self.turns)

    def clear(self):
        """清空对话记忆"""
        self.turns = []
        self.summaries = []
        self._save_memory()

    def _check_and_summarize(self):
        """
        检查是否需要生成摘要

        当对话轮数达到阈值时，生成摘要并清理早期对话
        """
        total_turns = len(self.turns)

        # 每10轮生成一次摘要
        if total_turns % 10 == 0 and total_turns > 5:
            log(f"[对话记忆] 轮数达到 {total_turns}，准备生成摘要")
            # 摘要生成将在 SummaryGenerator 中实现
            # 这里只是标记需要摘要
            self._mark_needs_summary()

    def _mark_needs_summary(self):
        """标记需要生成摘要"""
        # 将早期对话标记为需要摘要
        # 实际的摘要生成由 SummaryGenerator 完成
        pass

    def _format_turns(self, turns: List[ConversationTurn]) -> str:
        """格式化对话轮次"""
        lines = []
        for turn in turns:
            lines.append(f"用户: {turn.user_input}")
            lines.append(f"助手: {turn.assistant_response}")
            lines.append("")  # 空行分隔
        return "\n".join(lines)

    def _load_memory(self):
        """从文件加载记忆"""
        memory_file = self._get_memory_file()

        if not memory_file.exists():
            return

        try:
            with open(memory_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 恢复对话轮次
            self.turns = [
                ConversationTurn.from_dict(turn_data)
                for turn_data in data.get("turns", [])
            ]

            # 恢复摘要
            self.summaries = data.get("summaries", [])

            log(f"[对话记忆] 加载了 {len(self.turns)} 轮对话，{len(self.summaries)} 个摘要")

        except Exception as e:
            log(f"[对话记忆] 加载失败: {e}")

    def _save_memory(self):
        """保存记忆到文件"""
        memory_file = self._get_memory_file()

        try:
            data = {
                "session_id": self.session_id,
                "turns": [turn.to_dict() for turn in self.turns],
                "summaries": self.summaries,
                "updated_at": datetime.now().isoformat()
            }

            # 确保目录存在
            memory_file.parent.mkdir(parents=True, exist_ok=True)

            with open(memory_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

        except Exception as e:
            log(f"[对话记忆] 保存失败: {e}")

    def _get_memory_file(self) -> Path:
        """获取记忆文件路径"""
        memory_dir = Path(self.settings.storage_dir) / "conversations"
        return memory_dir / f"{self.session_id}.json"


# 全局会话记忆管理
_conversation_memories: Dict[str, ConversationMemory] = {}


def get_conversation_memory(session_id: str = "default") -> ConversationMemory:
    """
    获取对话记忆实例

    Args:
        session_id: 会话ID

    Returns:
        ConversationMemory 实例
    """
    global _conversation_memories

    if session_id not in _conversation_memories:
        _conversation_memories[session_id] = ConversationMemory(session_id)

    return _conversation_memories[session_id]
