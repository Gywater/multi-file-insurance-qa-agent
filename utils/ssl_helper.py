"""
SSL 证书处理辅助模块
用于处理本地 Elasticsearch 的自签名证书
"""
import ssl
import warnings
from typing import Optional
import httpx


def create_ssl_context(verify_certs: bool = False) -> Optional[ssl.SSLContext]:
    """
    创建 SSL 上下文

    Args:
        verify_certs: 是否验证证书（开发环境通常设为 False）

    Returns:
        SSL 上下文对象
    """
    if not verify_certs:
        # 禁用证书验证警告
        warnings.filterwarnings("ignore", message="Unverified HTTPS request")
        return None
    else:
        # 创建验证证书的 SSL 上下文
        return ssl.create_default_context()


def get_http_client(verify_certs: bool = False) -> httpx.Client:
    """
    获取配置好的 HTTP 客户端

    Args:
        verify_certs: 是否验证证书

    Returns:
        httpx.Client 实例
    """
    return httpx.Client(verify=verify_certs)


def get_async_http_client(verify_certs: bool = False) -> httpx.AsyncClient:
    """
    获取配置好的异步 HTTP 客户端

    Args:
        verify_certs: 是否验证证书

    Returns:
        httpx.AsyncClient 实例
    """
    return httpx.AsyncClient(verify=verify_certs)
