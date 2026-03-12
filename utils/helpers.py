"""
辅助函数模块
提供通用的辅助函数
"""
import hashlib
import os
import json
from typing import Any, Dict, List
from datetime import datetime


def calculate_file_hash(file_path: str) -> str:
    """
    计算文件的 SHA256 哈希值

    Args:
        file_path: 文件路径

    Returns:
        文件的 SHA256 哈希值（十六进制字符串）
    """
    sha256_hash = hashlib.sha256()

    with open(file_path, "rb") as f:
        # 分块读取文件以处理大文件
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)

    return f"sha256:{sha256_hash.hexdigest()}"


def get_file_size(file_path: str) -> int:
    """
    获取文件大小

    Args:
        file_path: 文件路径

    Returns:
        文件大小（字节）
    """
    return os.path.getsize(file_path)


def get_file_modification_time(file_path: str) -> str:
    """
    获取文件修改时间

    Args:
        file_path: 文件路径

    Returns:
        ISO 格式的修改时间字符串
    """
    timestamp = os.path.getmtime(file_path)
    return datetime.fromtimestamp(timestamp).isoformat() + "Z"


def format_timestamp() -> str:
    """
    获取当前时间戳（ISO 格式）

    Returns:
        ISO 格式的时间字符串
    """
    return datetime.utcnow().isoformat() + "Z"


def safe_json_loads(json_str: str, default: Any = None) -> Any:
    """
    安全的 JSON 解析

    Args:
        json_str: JSON 字符串
        default: 解析失败时的默认值

    Returns:
        解析结果或默认值
    """
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default


def safe_json_dumps(obj: Any, default: Any = None) -> str:
    """
    安全的 JSON 序列化

    Args:
        obj: 要序列化的对象
        default: 序列化失败时的默认值

    Returns:
        JSON 字符串或默认值
    """
    try:
        return json.dumps(obj, ensure_ascii=False, indent=2)
    except (TypeError, ValueError):
        return default if default is not None else "{}"


def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """
    将列表分块

    Args:
        lst: 原始列表
        chunk_size: 每块大小

    Returns:
        分块后的列表
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    截断文本

    Args:
        text: 原始文本
        max_length: 最大长度
        suffix: 截断后缀

    Returns:
        截断后的文本
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def ensure_dir_exists(dir_path: str) -> None:
    """
    确保目录存在，不存在则创建

    Args:
        dir_path: 目录路径
    """
    os.makedirs(dir_path, exist_ok=True)


def get_file_extension(file_path: str) -> str:
    """
    获取文件扩展名（小写）

    Args:
        file_path: 文件路径

    Returns:
        文件扩展名（包含点号，如 .txt）
    """
    return os.path.splitext(file_path)[1].lower()


def is_supported_file(file_path: str, supported_extensions: List[str]) -> bool:
    """
    检查文件是否受支持

    Args:
        file_path: 文件路径
        supported_extensions: 支持的扩展名列表

    Returns:
        是否支持
    """
    ext = get_file_extension(file_path)
    return ext in supported_extensions


def merge_dicts(*dicts: Dict[str, Any]) -> Dict[str, Any]:
    """
    合并多个字典

    Args:
        *dicts: 要合并的字典

    Returns:
        合并后的字典
    """
    result = {}
    for d in dicts:
        result.update(d)
    return result
