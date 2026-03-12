"""
发送邮件工具

使用 SMTP 发送电子邮件
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from typing import List, Dict, Any, Optional
from pathlib import Path
from pydantic import BaseModel, Field

from langchain_core.tools import StructuredTool

from config.settings import get_settings
from utils.logger import setup_logging, log

logger = setup_logging()


class EmailInput(BaseModel):
    """邮件工具输入参数"""
    to: str = Field(description="收件人邮箱地址")
    subject: str = Field(description="邮件主题")
    body: str = Field(description="邮件正文")
    attachments: List[str] = Field(default=[], description="附件文件路径列表")


class EmailTool:
    """
    发送邮件工具

    向用户发送电子邮件
    """

    def __init__(self):
        """初始化邮件工具"""
        self.settings = get_settings()
        self.name = "send_email_tool"
        self.description = """
        向用户发送电子邮件。
        使用场景：用户要求发送产品资料、详细报价方案、理赔指导材料等。
        输入：收件人邮箱、邮件主题、邮件正文、附件列表
        输出：发送成功/失败状态
        """

    def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        attachments: List[str] = None
    ) -> str:
        """
        发送邮件

        Args:
            to: 收件人邮箱
            subject: 邮件主题
            body: 邮件正文（支持 HTML）
            attachments: 附件文件路径列表

        Returns:
            发送结果信息
        """
        try:
            log(f"[邮件工具] 准备发送邮件到: {to}")

            # 检查邮件配置
            if not self.settings.mail_enabled:
                log("[邮件工具] 邮件功能未启用")
                return "邮件功能未启用，请联系管理员。"

            # 创建邮件
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.settings.mail_from
            msg['To'] = to

            # 添加正文
            html_part = MIMEText(body, 'html', 'utf-8')
            msg.attach(html_part)

            # 添加附件
            if attachments:
                for attachment_path in attachments:
                    if Path(attachment_path).exists():
                        with open(attachment_path, 'rb') as f:
                            part = MIMEApplication(
                                f.read(),
                                Name=Path(attachment_path).name
                            )
                        part['Content-Disposition'] = f'attachment; filename="{Path(attachment_path).name}"'
                        msg.attach(part)
                        log(f"[邮件工具] 添加附件: {attachment_path}")
                    else:
                        log(f"[邮件工具] 附件不存在: {attachment_path}")

            # 发送邮件
            if self.settings.mail_use_tls:
                server = smtplib.SMTP(self.settings.mail_server, self.settings.mail_port)
                server.starttls()
            else:
                server = smtplib.SMTP(self.settings.mail_server, self.settings.mail_port)

            if self.settings.mail_username and self.settings.mail_password:
                server.login(self.settings.mail_username, self.settings.mail_password)

            server.send_message(msg)
            server.quit()

            log(f"[邮件工具] 邮件发送成功: {to}")
            return f"邮件已成功发送到 {to}"

        except Exception as e:
            log(f"[邮件工具] 发送失败: {e}")
            return f"邮件发送失败: {str(e)}"

    def as_tool(self) -> StructuredTool:
        """
        转换为 LangChain 工具

        Returns:
            LangChain StructuredTool 实例
        """
        return StructuredTool.from_function(
            func=self.send_email,
            name=self.name,
            description=self.description,
            args_schema=EmailInput
        )


def get_email_tool() -> EmailTool:
    """
    获取邮件工具实例

    Returns:
        EmailTool 实例
    """
    return EmailTool()
