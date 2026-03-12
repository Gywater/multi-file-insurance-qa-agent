"""
生成报告工具

生成保险方案或分析报告
"""
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
from pydantic import BaseModel, Field

from langchain_core.tools import StructuredTool
from langchain_core.messages import HumanMessage, SystemMessage

from config.settings import get_settings
from prompt.prompt_manager import get_prompt_manager
from utils.logger import setup_logging, log

logger = setup_logging()


class ReportInput(BaseModel):
    """报告工具输入参数"""
    report_type: str = Field(
        description="报告类型：insurance_plan(保险方案), product_comparison(产品对比), risk_assessment(风险评估), claim_guide(理赔指南)"
    )
    content: Dict[str, Any] = Field(description="报告内容数据")
    format: str = Field(default="markdown", description="输出格式：markdown, html, text")


class ReportTool:
    """
    生成报告工具

    生成保险方案或分析报告
    """

    def __init__(self, llm=None):
        """
        初始化报告工具

        Args:
            llm: LangChain LLM 实例
        """
        self.settings = get_settings()
        self.prompt_manager = get_prompt_manager()
        self.llm = llm
        self.name = "generate_report_tool"
        self.description = """
        生成保险方案或分析报告。
        使用场景：用户需要完整的保险方案、产品对比分析、风险评估报告、理赔指南等。
        输入：报告类型、内容数据、输出格式
        输出：生成的报告内容
        """

    def generate_report(
        self,
        report_type: str,
        content: Dict[str, Any],
        format: str = "markdown"
    ) -> str:
        """
        生成报告

        Args:
            report_type: 报告类型
            content: 报告内容数据
            format: 输出格式

        Returns:
            生成的报告内容
        """
        try:
            log(f"[报告工具] 生成报告: type={report_type}, format={format}")

            # 根据报告类型生成
            if report_type == "insurance_plan":
                report = self._generate_insurance_plan(content)
            elif report_type == "product_comparison":
                report = self._generate_product_comparison(content)
            elif report_type == "risk_assessment":
                report = self._generate_risk_assessment(content)
            elif report_type == "claim_guide":
                report = self._generate_claim_guide(content)
            else:
                report = "不支持的报告类型"

            log(f"[报告工具] 报告生成成功，长度: {len(report)} 字符")
            return report

        except Exception as e:
            log(f"[报告工具] 生成失败: {e}")
            return f"报告生成失败: {str(e)}"

    def _generate_insurance_plan(self, content: Dict[str, Any]) -> str:
        """生成保险方案"""
        company = content.get("company", "某公司")
        employee_count = content.get("employee_count", 0)
        industry = content.get("industry", "未知")
        products = content.get("products", [])

        report = f"""# {company} 保险方案

## 公司信息
- **公司名称**: {company}
- **员工人数**: {employee_count} 人
- **所属行业**: {industry}

## 推荐产品

"""

        for i, product in enumerate(products, 1):
            report += f"### {i}. {product}\n"
            report += "- 产品特点\n"
            report += "- 保障范围\n"
            report += "- 保费说明\n\n"

        report += f"""
## 方案说明

本方案基于贵公司的实际情况设计，涵盖员工{employee_count}人，针对{industry}行业的特点。

## 下一步

如需了解详细信息或获取正式报价，请联系我们的专业顾问。

---

*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}*
"""
        return report

    def _generate_product_comparison(self, content: Dict[str, Any]) -> str:
        """生成产品对比"""
        products = content.get("products", [])

        report = "# 保险产品对比\n\n## 对比表格\n\n"
        report += "| 产品 | 保障范围 | 保费 | 特色 |\n"
        report += "|------|----------|------|------|\n"

        for product in products:
            name = product.get("name", "未知")
            coverage = product.get("coverage", "-")
            price = product.get("price", "-")
            feature = product.get("feature", "-")
            report += f"| {name} | {coverage} | {price} | {feature} |\n"

        report += f"\n*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n"
        return report

    def _generate_risk_assessment(self, content: Dict[str, Any]) -> str:
        """生成风险评估"""
        company = content.get("company", "某公司")
        risks = content.get("risks", [])

        report = f"# {company} 风险评估报告\n\n"

        for i, risk in enumerate(risks, 1):
            risk_name = risk.get("name", "未知风险")
            level = risk.get("level", "中")
            description = risk.get("description", "")
            suggestion = risk.get("suggestion", "")

            report += f"## {i}. {risk_name}\n"
            report += f"- **风险等级**: {level}\n"
            report += f"- **风险描述**: {description}\n"
            report += f"- **建议措施**: {suggestion}\n\n"

        report += f"\n*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n"
        return report

    def _generate_claim_guide(self, content: Dict[str, Any]) -> str:
        """生成理赔指南"""
        product = content.get("product", "某保险产品")

        report = f"""# {product} 理赔指南

## 理赔流程

### 1. 报案
- 时间要求：事故发生后 X 小时内
- 报案方式：电话、APP、官网

### 2. 准备材料
- 理赔申请书
- 身份证明
- 事故证明
- 医疗证明（如涉及）
- 其他相关材料

### 3. 提交申请
- 线上提交：通过 APP 或官网
- 线下提交：到服务网点

### 4. 等待审核
- 审核时间：X 个工作日
- 补充材料：如需要会通知

### 5. 赔付
- 赔付方式：银行转账
- 赔付时限：审核通过后 X 个工作日

## 注意事项

1. 及时报案，避免超过时效
2. 准备齐全材料，加快处理速度
3. 保持联系方式畅通
4. 如有疑问，及时咨询客服

---

*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}*
"""
        return report

    def as_tool(self) -> StructuredTool:
        """
        转换为 LangChain 工具

        Returns:
            LangChain StructuredTool 实例
        """
        return StructuredTool.from_function(
            func=self.generate_report,
            name=self.name,
            description=self.description,
            args_schema=ReportInput
        )


def get_report_tool(llm=None) -> ReportTool:
    """
    获取报告工具实例

    Args:
        llm: LangChain LLM 实例

    Returns:
        ReportTool 实例
    """
    return ReportTool(llm=llm)
