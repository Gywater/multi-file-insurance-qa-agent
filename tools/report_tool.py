"""
报告生成工具
参考：langchain-llamaindex-combined.py 第124-139行
"""
import os
from datetime import datetime
from pathlib import Path
from typing import Optional
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from agents.langchain_integration import create_llm

# 报告模板
REPORT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """你是一个专业的保险产品分析师。
根据以下问答记录，生成一份结构化的分析报告。

报告格式：
# {title}

## 概述
简要概括问题和答案的核心内容

## 核心要点
- 要点1
- 要点2
- 要点3

## 详细分析
详细展开分析内容

## 适用场景
说明该保险产品的适用场景

## 注意事项
列出需要注意的事项

## 参考来源
列出参考的文档来源

生成时间：{timestamp}
"""),
    ("human", """问题: {question}
回答: {answer}
相关文档来源: {sources}

请生成分析报告""")
])

@tool
def generate_report(
    question: str,
    answer: str,
    sources: list,
    output_format: str = "markdown",
    filename: Optional[str] = None
) -> str:
    """
    生成分析报告

    参数:
        question: 用户问题
        answer: AI回答
        sources: 参考来源列表
        output_format: 输出格式 (markdown/txt/pdf)
        filename: 输出文件名（可选）

    返回:
        报告内容
    """
    # 生成报告标题
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"保险分析报告_{timestamp}.md"

    # 调用LLM生成报告
    llm = create_llm(temperature=0.3)
    chain = REPORT_PROMPT | llm | StrOutputParser()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    title = f"保险产品分析报告 - {question[:30]}"

    report = chain.invoke({
        "title": title,
        "question": question,
        "answer": answer,
        "sources": ", ".join(sources),
        "timestamp": timestamp
    })

    # 保存到文件
    reports_dir = Path("storage/reports")
    reports_dir.mkdir(parents=True, exist_ok=True)

    filepath = reports_dir / filename
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(report)

    return f"报告已保存到: {filepath}\n\n{report}"


@tool
def save_report(content: str, filename: str) -> str:
    """
    保存报告到本地文件

    参数:
        content: 报告内容
        filename: 文件名

    返回:
        保存结果
    """
    reports_dir = Path("storage/reports")
    reports_dir.mkdir(parents=True, exist_ok=True)

    filepath = reports_dir / filename
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    return f"报告已保存到: {filepath}"
