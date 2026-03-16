"""
邮件发送工具
使用QQ邮箱SMTP发送邮件
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from typing import Optional, List
from pathlib import Path

from langchain_core.tools import tool

from config.settings import get_settings

@tool
def send_email(
    recipient: str,
    subject: str,
    content: str,
    attachments: Optional[List[str]] = None
) -> str:
    """
    发送邮件工具

    参数:
        recipient: 收件人邮箱
        subject: 邮件主题
        content: 邮件正文
        attachments: 附件列表（可选）

    返回:
        发送结果
    """
    settings = get_settings()

    # 创建邮件对象
    msg = MIMEMultipart()
    msg['From'] = settings.mail_qq_username
    msg['To'] = recipient
    msg['Subject'] = subject

    # 添加正文
    msg.attach(MIMEText(content, 'plain', 'utf-8'))

    # 添加附件
    if attachments:
        for file_path in attachments:
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    part = MIMEApplication(f.read(), Name=os.path.basename(file_path))
                part['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
                msg.attach(part)

    try:
        # 连接SMTP服务器
        if settings.smtp_use_ssl:
            server = smtplib.SMTP_SSL(settings.smtp_server, settings.smtp_port)
        else:
            server = smtplib.SMTP(settings.smtp_server, settings.smtp_port)
            server.starttls()

        # 登录
        server.login(settings.mail_qq_username, settings.mail_qq_password)

        # 发送邮件
        server.send_message(msg)
        server.quit()

        return f"邮件已成功发送至 {recipient}"

    except Exception as e:
        return f"邮件发送失败: {str(e)}"


@tool
def send_report_email(
    recipient: str,
    report_filepath: str,
    subject: Optional[str] = None
) -> str:
    """
    发送报告邮件

    参数:
        recipient: 收件人邮箱
        report_filepath: 报告文件路径
        subject: 邮件主题（可选）

    返回:
        发送结果
    """
    if not subject:
        subject = "保险产品分析报告"

    # 读取报告内容
    with open(report_filepath, 'r', encoding='utf-8') as f:
        content = f"您好，\n\n附件是最新的保险产品分析报告，请查收。\n\n此邮件由系统自动发送。"

    # 发送邮件
    return send_email.invoke({
        "recipient": recipient,
        "subject": subject,
        "content": content,
        "attachments": [report_filepath]
    })
