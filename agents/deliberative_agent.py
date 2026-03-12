"""
深思层 Agent

处理复杂任务，进行深入分析和推理
"""
from typing import Dict, Any, Optional, List
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

from config.settings import get_settings
from prompt.prompt_manager import get_prompt_manager
from agents.tools.retrieval_tool import get_retrieval_tool
from agents.tools.email_tool import get_email_tool
from agents.tools.report_tool import get_report_tool
from memory.conversation_memory import get_conversation_memory
from utils.logger import setup_logging, log

logger = setup_logging()


class DeliberativeAgent:
    """
    深思层 Agent

    处理复杂的任务：
    - 需要多信息源整合
    - 需要分析或推理
    - 涉及产品对比或方案设计
    - 需要多步推理
    - 较长响应时间（3-30 秒）
    """

    def __init__(self, llm=None):
        """
        初始化深思层

        Args:
            llm: LangChain LLM 实例
        """
        self.settings = get_settings()
        self.prompt_manager = get_prompt_manager()
        self.llm = llm

        # 初始化工具
        self.retrieval_tool = get_retrieval_tool()
        self.email_tool = get_email_tool()
        self.report_tool = get_report_tool(llm=llm)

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
            context: 上下文信息，包含评估结果

        Returns:
            处理结果
        """
        try:
            log(f"[深思层] 处理查询: {query}")

            # 获取对话记忆
            memory = get_conversation_memory(session_id)
            memory_context = memory.get_memory_context()

            # 获取任务评估结果
            evaluation = context.get("evaluation", {}) if context else {}

            # 根据任务类型处理
            task_type = evaluation.get("task_type", "information_query")

            if task_type == "plan_design":
                result = self._handle_plan_design(query, memory, memory_context, evaluation)
            elif task_type == "comparison":
                result = self._handle_comparison(query, memory, memory_context, evaluation)
            elif task_type == "action":
                result = self._handle_action(query, memory, memory_context, evaluation)
            else:
                # 默认处理为信息查询
                result = self._handle_information_query(query, memory, memory_context, evaluation)

            log(f"[深思层] 处理完成")

            return result

        except Exception as e:
            log(f"[深思层] 处理失败: {e}")
            import traceback
            traceback.print_exc()

            return {
                "answer": f"抱歉，处理您的问题时出错：{str(e)}",
                "layer": "deliberative",
                "error": str(e)
            }

    def _handle_information_query(
        self,
        query: str,
        memory,
        memory_context: Dict[str, Any],
        evaluation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """处理信息查询"""
        # 多次检索获取信息
        retrieved_docs = self._multi_source_retrieval(query)

        # 获取上下文感知提示词
        context_prompt = self.prompt_manager.get_context_aware_prompt(
            current_query=query,
            conversation_summary=memory_context.get("conversation_summary", ""),
            recent_conversation=memory_context.get("recent_conversation", ""),
            recent_rounds=5
        )

        # 获取 RAG 提示词
        rag_prompt = self.prompt_manager.get_rag_prompt(
            query=query,
            retrieved_docs=retrieved_docs
        )

        # 构建消息
        system_prompt = self.prompt_manager.get_system_prompt()

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=context_prompt + "\n\n" + rag_prompt)
        ]

        # 调用 LLM
        response = self.llm.invoke(messages)
        answer = response.content

        # 保存到对话记忆
        memory.add_turn(
            user_input=query,
            assistant_response=answer,
            metadata={"layer": "deliberative", "task_type": "information_query"}
        )

        return {
            "answer": answer,
            "layer": "deliberative",
            "task_type": "information_query",
            "sources": ["retrieval_tool"]
        }

    def _handle_plan_design(
        self,
        query: str,
        memory,
        memory_context: Dict[str, Any],
        evaluation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """处理方案设计"""
        # 提取关键信息
        company_info = self._extract_company_info(query)

        # 检索相关信息
        retrieved_docs = self.retrieval_tool.retrieve(query, top_k=5)

        # 生成方案
        report_content = {
            "company": company_info.get("company", "某公司"),
            "employee_count": company_info.get("employee_count", 0),
            "industry": company_info.get("industry", "未知"),
            "products": self._recommend_products(query, retrieved_docs)
        }

        report = self.report_tool.generate_report(
            report_type="insurance_plan",
            content=report_content,
            format="markdown"
        )

        # 生成回答
        answer = f"""根据贵公司的情况，我为您设计了以下保险方案：

{report}

如需获取详细报价或发送到邮箱，请告知我。
"""

        # 保存到对话记忆
        memory.add_turn(
            user_input=query,
            assistant_response=answer,
            metadata={
                "layer": "deliberative",
                "task_type": "plan_design",
                "company_info": company_info
            }
        )

        return {
            "answer": answer,
            "layer": "deliberative",
            "task_type": "plan_design",
            "sources": ["retrieval_tool", "report_tool"],
            "report": report_content
        }

    def _handle_comparison(
        self,
        query: str,
        memory,
        memory_context: Dict[str, Any],
        evaluation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """处理对比分析 - 使用 ReactiveAgent 方式"""
        # 识别要对比的产品
        products = self._extract_products_for_comparison(query)

        log(f"[深思层] 对比分析 - 识别的产品: {products}")

        # 如果识别到具体产品（如重疾险、医疗险），使用 ReactiveAgent 方式
        # 这样更简单，LLM 可以直接生成对比说明
        if products and len(products) >= 2:
            log(f"[深思层] 使用 ReactiveAgent 方式生成对比")

            # 构建对比提示词
            comparison_prompt = f"""请对比以下{len(products)}个保险产品的区别：

{chr(10).join([f"{i+1}. {product}" for i, product in enumerate(products)])}

请从以下几个方面进行对比：
1. 保障范围：每个产品主要保障什么风险
2. 理赔方式：如何申请理赔，需要什么材料
3. 适用人群：适合哪些人群购买
4. 优缺点：各自的优势和限制

请使用清晰的对比表格和详细说明。"""

            # 检索相关文档
            log(f"[深思层] 开始检索对比相关信息")
            retrieved_docs = self.retrieval_tool.retrieve(query, top_k=5)
            log(f"[深思层] 检索完成，文档长度: {len(retrieved_docs)} 字符")

            # 获取系统提示词
            system_prompt = self.prompt_manager.get_system_prompt()

            # 获取 RAG 提示词
            rag_prompt = self.prompt_manager.get_rag_prompt(
                query=comparison_prompt,
                retrieved_docs=retrieved_docs
            )

            # 构建消息
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=rag_prompt)
            ]

            # 调用 LLM
            import time
            log(f"[深思层] 开始调用 LLM 生成对比")
            start_time = time.time()
            response = self.llm.invoke(messages)
            end_time = time.time()
            elapsed_time = end_time - start_time
            answer = response.content
            log(f"[深思层] LLM 对比生成完成，耗时: {elapsed_time:.2f}s，回答长度: {len(answer)} 字符")

            # 保存到对话记忆
            memory.add_turn(
                user_input=query,
                assistant_response=answer,
                metadata={
                    "layer": "reactive",
                    "task_type": "comparison",
                    "products": products,
                    "processing_time": elapsed_time
                }
            )

            return {
                "answer": answer,
                "layer": "reactive",
                "task_type": "comparison",
                "processing_time": elapsed_time,
                "sources": ["retrieval_tool"]
            }

        # 如果没有识别到产品，使用信息查询方式
        else:
            log(f"[深思层] 未识别到具体产品，使用信息查询方式")
            return self._handle_information_query(query, memory, memory_context, evaluation)

    def _handle_action(
        self,
        query: str,
        memory,
        memory_context: Dict[str, Any],
        evaluation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """处理操作任务"""
        query_lower = query.lower()

        # 发送邮件
        if "发送" in query_lower or "邮件" in query_lower:
            return self._handle_send_email(query, memory)

        # 生成报告
        if "生成" in query_lower or "报告" in query_lower:
            return self._handle_generate_report(query, memory)

        # 默认返回无法处理
        return {
            "answer": "抱歉，我不确定您想要执行什么操作。请告诉我您想要发送邮件还是生成报告？",
            "layer": "deliberative",
            "task_type": "action"
        }

    def _handle_send_email(self, query: str, memory) -> Dict[str, Any]:
        """处理发送邮件"""
        # 提取关键信息（实际应用中需要更复杂的NLP）
        return {
            "answer": "我可以帮您发送邮件。请提供以下信息：\n1. 收件人邮箱地址\n2. 邮件主题\n3. 需要发送的内容或资料",
            "layer": "deliberative",
            "task_type": "action",
            "action": "send_email",
            "status": "awaiting_input"
        }

    def _handle_generate_report(self, query: str, memory) -> Dict[str, Any]:
        """处理生成报告"""
        return {
            "answer": "我可以帮您生成报告。请告诉我您需要生成什么类型的报告：\n1. 保险方案\n2. 产品对比\n3. 风险评估\n4. 理赔指南",
            "layer": "deliberative",
            "task_type": "action",
            "action": "generate_report",
            "status": "awaiting_input"
        }

    def _multi_source_retrieval(self, query: str, rounds: int = 2) -> str:
        """多源检索"""
        all_docs = []

        # 第一轮：直接查询
        docs1 = self.retrieval_tool.retrieve(query, top_k=3)
        all_docs.append(docs1)

        # 第二轮：换一种表述
        # 简化实现：实际需要更智能的查询重写
        if "保障" in query:
            query_alt = query.replace("保障", "范围")
        elif "范围" in query:
            query_alt = query.replace("范围", "保障")
        else:
            query_alt = query + " 相关内容"

        docs2 = self.retrieval_tool.retrieve(query_alt, top_k=3)
        all_docs.append(docs2)

        # 合并结果
        return "\n\n".join(all_docs)

    def _extract_company_info(self, query: str) -> Dict[str, Any]:
        """从查询中提取公司信息"""
        # 简化实现：实际需要更复杂的NLP
        info = {
            "company": "某公司",
            "employee_count": 0,
            "industry": "未知"
        }

        query_lower = query.lower()

        # 提取人数
        import re
        numbers = re.findall(r'(\d+)\s*[人名口]', query)
        if numbers:
            info["employee_count"] = int(numbers[0])

        # 简单的行业识别
        industries = ["互联网", "制造", "建筑", "金融", "教育", "医疗", "零售"]
        for industry in industries:
            if industry in query:
                info["industry"] = industry
                break

        return info

    def _recommend_products(self, query: str, retrieved_docs: str) -> List[str]:
        """推荐产品"""
        # 简化实现：基于检索结果推荐
        # 实际需要更复杂的分析

        # 默认推荐
        products = ["雇主责任险", "团体意外险"]

        # 根据查询调整
        query_lower = query.lower()

        if "责任险" in query_lower:
            products = ["雇主责任险"]
        elif "意外险" in query_lower:
            products = ["团体意外险"]
        elif "财产" in query_lower:
            products = ["财产一切险"]
        elif "装修" in query_lower:
            products = ["平安装修保"]

        return products

    def _extract_products_for_comparison(self, query: str) -> List[str]:
        """提取需要对比的产品"""
        products = []

        query_lower = query.lower()

        # 常见产品名称（扩展版本）
        all_products = [
            # 财产险
            "雇主责任险", "团体意外险", "财产一切险",
            "平安装修保", "施工保", "雇主安心保",
            # 人身险
            "重疾险", "重大疾病保险", "医疗险", "医疗保险",
            "意外险", "意外伤害保险", "寿险", "人寿保险",
            "年金险", "养老险"
        ]

        for product in all_products:
            if product.lower() in query_lower:
                products.append(product)

        # 如果没有明确的产品，不生成对比报告
        # 改为让 ReactiveAgent 处理
        if not products:
            # 返回空列表，让调用方知道无法识别产品
            return []

        return products
