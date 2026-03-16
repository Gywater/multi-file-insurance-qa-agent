"""
配置模块 - 环境变量和全局配置
使用 pydantic-settings 进行类型安全的配置管理
"""
import os
from typing import Optional, Literal
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置类"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # ========================================
    # DashScope API
    # ========================================
    dashscope_api_key: str = Field(..., description="DashScope API Key")

    # ========================================
    # Elasticsearch
    # ========================================
    elasticsearch_username: str = Field(default="elastic", description="Elasticsearch 用户名")
    elasticsearch_password: str = Field(..., description="Elasticsearch 密码")
    elasticsearch_host: str = Field(default="https://localhost:9200", description="Elasticsearch 地址")
    elasticsearch_verify_certs: bool = Field(default=False, description="是否验证 SSL 证书")

    @property
    def elasticsearch_url(self) -> str:
        """获取 Elasticsearch 完整 URL"""
        return self.elasticsearch_host

    # ========================================
    # QQ Mail SMTP (后续实现)
    # ========================================
    mail_qq_username: Optional[str] = Field(default=None, description="QQ 邮箱用户名")
    mail_qq_password: Optional[str] = Field(default=None, description="QQ 邮箱授权码")
    smtp_server: str = Field(default="smtp.qq.com", description="SMTP 服务器")
    smtp_port: int = Field(default=465, description="SMTP 端口")
    smtp_use_ssl: bool = Field(default=True, description="是否使用 SSL")

    # ========================================
    # Application
    # ========================================
    app_host: str = Field(default="0.0.0.0", description="应用监听地址")
    app_port: int = Field(default=8000, description="应用监听端口")
    api_host: str = Field(default="localhost", description="API客户端连接地址（前端连接后端使用）")
    debug: bool = Field(default=True, description="调试模式")
    log_level: str = Field(default="INFO", description="日志级别")

    # ========================================
    # Features
    # ========================================
    enable_file_watcher: bool = Field(default=False, description="是否启用文件监听")

    # ========================================
    # Model Settings
    # ========================================
    llm_model: str = Field(default="qwen-plus", description="LLM 模型名称")
    llm_temperature: float = Field(default=0.1, description="LLM 温度参数")
    llm_top_p: float = Field(default=0.8, description="LLM top_p 参数")
    llm_max_tokens: int = Field(default=2000, description="LLM 最大 token 数")

    embedding_model: str = Field(default="text-embedding-v4", description="Embedding 模型")
    embedding_dims: int = Field(default=1024, description="Embedding 向量维度")
    embedding_batch_size: int = Field(default=10, description="Embedding 批处理大小")

    # ========================================
    # RAG Settings
    # ========================================
    retrieval_top_k: int = Field(default=5, description="检索返回文档数")
    retrieval_similarity_threshold: float = Field(default=0.7, description="检索相似度阈值")
    chunk_size: int = Field(default=1000, description="文档分块大小")
    chunk_overlap: int = Field(default=200, description="文档分块重叠大小")

    # ========================================
    # Conversation Settings
    # ========================================
    conversation_summary_threshold: int = Field(default=5, description="对话汇总阈值（轮）")
    max_conversation_history: int = Field(default=20, description="最大对话历史轮数")

    # ========================================
    # Paths
    # ========================================
    @property
    def docs_dir(self) -> str:
        """文档目录"""
        return os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs")

    @property
    def storage_dir(self) -> str:
        """存储目录"""
        return os.path.join(os.path.dirname(os.path.dirname(__file__)), "storage")

    @property
    def index_dir(self) -> str:
        """索引目录"""
        return os.path.join(self.storage_dir, "index")

    @property
    def reports_dir(self) -> str:
        """报告目录"""
        return os.path.join(self.storage_dir, "reports")

    @property
    def manifest_path(self) -> str:
        """manifest 文件路径"""
        return os.path.join(self.storage_dir, "manifest.json")


# 全局配置实例
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """获取配置单例"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reload_settings() -> Settings:
    """重新加载配置"""
    global _settings
    _settings = Settings()
    return _settings
