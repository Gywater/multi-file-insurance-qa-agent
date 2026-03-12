"""
协调层 Agent

评估任务复杂度并路由到合适的处理层
"""
from typing import Dict, Any, Optional, List
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

from config.settings import get_settings
from prompt.prompt_manager import get_prompt_manager
from utils.logger import setup_logging, log

logger = setup_logging()


class Coordinator:
    """
    协调层 Agent

    负责任务评估和路由决策：
    - 分析用户查询
    - 评估任务复杂度
    - 识别任务类型
    - 选择处理策略
    - 路由到合适的处理层
    """

    def __init__(self, llm=None):
        """
        初始化协调层

        Args:
            llm: LangChain LLM 实例
        """
        self.settings = get_settings()
        self.prompt_manager = get_prompt_manager()
        self.llm = llm

    def evaluate_task(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        评估任务复杂度和类型

        Args:
            query: 用户查询
            context: 上下文信息

        Returns:
            任务评估结果
        """
        log(f"[协调层] 评估任务: {query}")

        query_lower = query.lower()

        # 任务复杂度评估
        complexity = self._assess_complexity(query, context)

        # 任务类型识别
        task_type = self._identify_task_type(query, context)

        # 处理策略决策
        strategy = self._decide_strategy(complexity, task_type)

        result = {
            "complexity": complexity,
            "task_type": task_type,
            "strategy": strategy,
            "requires_tools": self._requires_tools(query, task_type),
            "estimated_time": self._estimate_time(complexity)
        }

        log(f"[协调层] 评估结果: complexity={complexity}, type={task_type}, strategy={strategy}")

        return result

    def _assess_complexity(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        评估任务复杂度

        Args:
            query: 用户查询
            context: 上下文

        Returns:
            复杂度级别: simple, medium, complex
        """
        query_lower = query.lower()

        # 复杂任务特征
        complex_features = [
            "公司", "人", "行业", "预算", "成本", "控制",
            "方案", "设计", "规划", "配置", "推荐",
            "对比", "区别", "差异", "比较", "分析",
            "生成", "报告", "发送", "邮件"
        ]

        # 中等任务特征
        medium_features = [
            "怎么样", "如何", "怎么", "哪个",
            "保障", "范围", "责任", "理赔", "流程"
        ]

        # 检查复杂度
        for feature in complex_features:
            if feature in query_lower:
                # 进一步检查是否需要多步推理
                if "公司" in query_lower or "人" in query_lower or "预算" in query_lower:
                    return "complex"
                return "medium"

        for feature in medium_features:
            if feature in query_lower:
                return "medium"

        # 默认为简单任务
        return "simple"

    def _identify_task_type(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        识别任务类型

        Args:
            query: 用户查询
            context: 上下文

        Returns:
            任务类型
        """
        query_lower = query.lower()

        # 信息查询类
        info_keywords = ["是什么", "什么是", "有哪些", "包括", "保障", "范围", "责任"]
        for keyword in info_keywords:
            if keyword in query_lower:
                return "information_query"

        # 方案设计类
        plan_keywords = ["方案", "设计", "规划", "配置", "推荐", "应该"]
        for keyword in plan_keywords:
            if keyword in query_lower:
                return "plan_design"

        # 对比分析类
        compare_keywords = ["对比", "区别", "差异", "比较", "哪个好", "优劣"]
        for keyword in compare_keywords:
            if keyword in query_lower:
                return "comparison"

        # 操作执行类
        action_keywords = ["发送", "生成", "报告", "邮件"]
        for keyword in action_keywords:
            if keyword in query_lower:
                return "action"

        # 默认为信息查询
        return "information_query"

    def _decide_strategy(self, complexity: str, task_type: str) -> str:
        """
        决定处理策略

        Args:
            complexity: 复杂度
            task_type: 任务类型

        Returns:
            处理策略: reactive, deliberative
        """
        # 简单任务 -> 快速响应层
        if complexity == "simple":
            return "reactive"

        # 中等任务 -> 深思层
        if complexity == "medium":
            return "deliberative"

        # 复杂任务 -> 深思层（需要深入分析）
        if complexity == "complex":
            return "deliberative"

        return "reactive"

    def _requires_tools(self, query: str, task_type: str) -> List[str]:
        """
        判断是否需要工具

        Args:
            query: 用户查询
            task_type: 任务类型

        Returns:
            需要的工具列表
        """
        tools = []

        query_lower = query.lower()

        # 信息查询需要检索工具
        if task_type == "information_query":
            tools.append("retrieval")

        # 对比分析需要检索工具
        if task_type == "comparison":
            tools.append("retrieval")

        # 方案设计需要检索和报告工具
        if task_type == "plan_design":
            tools.extend(["retrieval", "report"])

        # 操作任务需要相应工具
        if task_type == "action":
            if "发送" in query_lower or "邮件" in query_lower:
                tools.append("email")
            if "生成" in query_lower or "报告" in query_lower:
                tools.append("report")

        return tools

    def _estimate_time(self, complexity: str) -> str:
        """
        估计处理时间

        Args:
            complexity: 复杂度

        Returns:
            预计时间
        """
        if complexity == "simple":
            return "< 3秒"
        elif complexity == "medium":
            return "3-10秒"
        else:  # complex
            return "10-30秒"
