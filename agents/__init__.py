"""
Agent 模块

同时支持：
- LangGraph工作流（新增，推荐使用）
- 三层Agent架构（原有实现，向后兼容）
"""
from agents.graph import create_insurance_qa_workflow
from agents.state import InsuranceQAState, create_initial_state

# 保留原有接口（向后兼容）
from agents.reactive_agent import ReactiveAgent
from agents.coordinator import Coordinator
from agents.deliberative_agent import DeliberativeAgent
from agents.agent_factory import AgentFactory, get_agent_factory

__all__ = [
    # LangGraph工作流（推荐使用）
    "create_insurance_qa_workflow",
    "InsuranceQAState",
    "create_initial_state",

    # 原有接口（向后兼容）
    "ReactiveAgent",
    "Coordinator",
    "DeliberativeAgent",
    "AgentFactory",
    "get_agent_factory"
]
