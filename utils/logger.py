"""
日志配置模块
使用 structlog 实现结构化日志
"""
import sys
import logging
from typing import Optional
from config.settings import get_settings


def setup_logging(
    level: Optional[str] = None,
    log_file: Optional[str] = None
) -> logging.Logger:
    """
    设置日志配置

    Args:
        level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: 日志文件路径（可选）

    Returns:
        配置好的 logger 实例
    """
    settings = get_settings()
    log_level = level or settings.log_level

    # 创建 logger
    logger = logging.getLogger("insurance_qa")
    logger.setLevel(getattr(logging, log_level.upper()))

    # 防止重复添加 handlers
    if logger.handlers:
        return logger

    # 日志格式
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # 控制台 handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 文件 handler（默认输出到 logs/app.log）
    if log_file is None:
        from pathlib import Path
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        log_file = log_dir / "app.log"

    try:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        # 如果文件日志创建失败，继续使用控制台日志
        console_handler.handle(logging.LogRecord(
            name="insurance_qa",
            level=logging.WARNING,
            pathname="",
            lineno=0,
            msg=f"无法创建日志文件: {e}",
            args=(),
            exc_info=None
        ))

    return logger


def get_logger(name: str) -> logging.Logger:
    """
    获取 logger 实例

    Args:
        name: logger 名称

    Returns:
        logger 实例
    """
    return logging.getLogger(f"insurance_qa.{name}")


# 初始化默认 logger
_default_logger: Optional[logging.Logger] = None


def log(message: str, level: str = "INFO") -> None:
    """
    快捷日志记录

    Args:
        message: 日志消息
        level: 日志级别
    """
    global _default_logger
    if _default_logger is None:
        _default_logger = setup_logging()

    log_func = getattr(_default_logger, level.lower(), _default_logger.info)
    log_func(message)
