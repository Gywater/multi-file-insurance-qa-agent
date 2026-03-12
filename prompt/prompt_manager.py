"""
Prompt 管理模块

负责加载、格式化和提供所有提示词模板
"""
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from jinja2 import Template

from config.settings import get_settings


class PromptManager:
    """
    Prompt 模板管理器

    加载 YAML 格式的提示词模板，并提供格式化功能
    """

    def __init__(self):
        """初始化 Prompt 管理器"""
        self.settings = get_settings()
        self.templates_dir = Path(__file__).parent / "templates"
        self._templates: Dict[str, Dict[str, Any]] = {}
        self._jinja_templates: Dict[str, Template] = {}

        # 预加载所有模板
        self._load_all_templates()

    def _load_all_templates(self):
        """加载所有模板文件"""
        if not self.templates_dir.exists():
            raise FileNotFoundError(f"模板目录不存在: {self.templates_dir}")

        for template_file in self.templates_dir.glob("*.yaml"):
            template_name = template_file.stem
            self._load_template(template_name, template_file)

    def _load_template(self, name: str, file_path: Path):
        """
        加载单个模板文件

        Args:
            name: 模板名称
            file_path: 模板文件路径
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            template_data = yaml.safe_load(f)

        self._templates[name] = template_data

        # 创建 Jinja2 模板
        if 'template' in template_data:
            self._jinja_templates[name] = Template(template_data['template'])

    def get_template(self, name: str) -> Dict[str, Any]:
        """
        获取模板数据

        Args:
            name: 模板名称

        Returns:
            模板数据字典
        """
        if name not in self._templates:
            available = list(self._templates.keys())
            raise ValueError(
                f"模板 '{name}' 不存在。"
                f"可用模板: {', '.join(available)}"
            )

        return self._templates[name]

    def format_prompt(self, name: str, **kwargs) -> str:
        """
        格式化提示词模板

        Args:
            name: 模板名称
            **kwargs: 模板变量

        Returns:
            格式化后的提示词字符串
        """
        if name not in self._templates:
            raise ValueError(f"模板 '{name}' 不存在")

        template_data = self._templates[name]
        template_str = template_data.get('template', '')

        # 使用字符串替换而不是 Jinja2（因为模板使用 {variable} 语法）
        for key, value in kwargs.items():
            placeholder = "{" + key + "}"
            template_str = template_str.replace(placeholder, str(value))

        return template_str

    def get_system_prompt(self) -> str:
        """
        获取系统提示词

        Returns:
            系统提示词字符串
        """
        return self.format_prompt("system_prompt")

    def get_rag_prompt(
        self,
        query: str,
        retrieved_docs: str
    ) -> str:
        """
        获取 RAG 检索提示词

        Args:
            query: 用户查询
            retrieved_docs: 检索到的文档

        Returns:
            格式化后的 RAG 提示词
        """
        return self.format_prompt(
            "rag_retrieval",
            query=query,
            retrieved_docs=retrieved_docs
        )

    def get_memory_summary_prompt(
        self,
        conversation_history: str
    ) -> str:
        """
        获取对话摘要提示词

        Args:
            conversation_history: 对话历史

        Returns:
            格式化后的摘要提示词
        """
        return self.format_prompt(
            "memory_summary",
            conversation_history=conversation_history
        )

    def get_context_aware_prompt(
        self,
        current_query: str,
        conversation_summary: str,
        recent_conversation: str,
        recent_rounds: int = 5
    ) -> str:
        """
        获取上下文感知提示词

        Args:
            current_query: 当前用户问题
            conversation_summary: 对话摘要
            recent_conversation: 最近的对话
            recent_rounds: 最近对话轮数

        Returns:
            格式化后的上下文提示词
        """
        return self.format_prompt(
            "context_aware",
            current_query=current_query,
            conversation_summary=conversation_summary,
            recent_conversation=recent_conversation,
            recent_rounds=recent_rounds
        )

    def get_agent_tools_prompt(self) -> str:
        """
        获取 Agent 工具提示词

        Returns:
            Agent 工具说明提示词
        """
        return self.format_prompt("agent_tools")

    def get_coordinator_prompt(
        self,
        user_query: str,
        conversation_context: str = ""
    ) -> str:
        """
        获取 Agent 协调器提示词

        Args:
            user_query: 用户问题
            conversation_context: 对话上下文

        Returns:
            格式化后的协调器提示词
        """
        return self.format_prompt(
            "agent_coordinator",
            user_query=user_query,
            conversation_context=conversation_context
        )

    def list_templates(self) -> list[str]:
        """
        列出所有可用模板

        Returns:
            模板名称列表
        """
        return list(self._templates.keys())

    def get_template_info(self, name: str) -> Dict[str, Any]:
        """
        获取模板信息

        Args:
            name: 模板名称

        Returns:
            模板信息（包含 name, version, description）
        """
        template = self.get_template(name)
        return {
            "name": template.get("name", name),
            "version": template.get("version", "unknown"),
            "description": template.get("description", "")
        }


# 全局单例
_prompt_manager: Optional[PromptManager] = None


def get_prompt_manager() -> PromptManager:
    """
    获取全局 Prompt 管理器单例

    Returns:
        PromptManager 实例
    """
    global _prompt_manager
    if _prompt_manager is None:
        _prompt_manager = PromptManager()
    return _prompt_manager
