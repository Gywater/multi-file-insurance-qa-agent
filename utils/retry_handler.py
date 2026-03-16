"""
通用重试处理器

实现智能重试+降级的三层策略：
1. 可重试错误（网络错误）→ 指数退避重试
2. API错误（超时、配额）→ 直接降级
3. 重试失败 → 降级处理

参考：hybrid_wealth_advisor_langgraph.py 第156-189行
"""
import time
from typing import Callable, Any, Optional, Type, Tuple
from functools import wraps
from utils.logger import setup_logging, log

logger = setup_logging()


# ============================================================
# 异常类型定义
# ============================================================

class RetryableError(Exception):
    """可重试的错误（网络错误等临时性错误）"""
    pass


class NonRetryableError(Exception):
    """不可重试的错误（API错误、参数错误等）"""
    pass


# ============================================================
# 重试装饰器
# ============================================================

def retry_with_fallback(
    max_retries: int = 2,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0,
    retryable_exceptions: Tuple[Type[Exception], ...] = (RetryableError, ConnectionError, TimeoutError),
    non_retryable_exceptions: Tuple[Type[Exception], ...] = (NonRetryableError,)
):
    """
    带降级的重试装饰器

    Args:
        max_retries: 最大重试次数
        initial_delay: 初始重试延迟（秒）
        backoff_factor: 退避因子（每次重试延迟乘以这个值）
        retryable_exceptions: 可重试的异常类型
        non_retryable_exceptions: 不可重试的异常类型

    Returns:
        装饰器函数

    使用示例:
        @retry_with_fallback(max_retries=2, initial_delay=1.0)
        def call_llm_api(prompt: str) -> str:
            # 可能失败的操作
            return response
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None

            # ====================================================
            # 尝试执行（包括重试）
            # ====================================================
            for attempt in range(max_retries + 1):
                try:
                    # 尝试执行函数
                    result = func(*args, **kwargs)

                    # 成功：记录并返回
                    if attempt > 0:
                        log(f"[重试成功] 第{attempt}次重试后成功")

                    return result

                except non_retryable_exceptions as e:
                    # 不可重试错误：直接抛出
                    log(f"[ERROR] 不可重试错误: {type(e).__name__}: {e}")
                    raise

                except retryable_exceptions as e:
                    # 可重试错误：记录并决定是否重试
                    last_exception = e

                    if attempt < max_retries:
                        # 计算延迟时间（指数退避）
                        delay = initial_delay * (backoff_factor ** attempt)
                        log(f"[WARNING] 可重试错误: {type(e).__name__}: {e}")
                        log(f"[重试] 第{attempt + 1}次重试将在{delay:.1f}秒后开始...")

                        # 延迟后重试
                        time.sleep(delay)
                    else:
                        # 达到最大重试次数
                        log(f"[ERROR] 达到最大重试次数({max_retries}次)，重试失败")

                except Exception as e:
                    # 未预期的异常：包装后抛出
                    log(f"[ERROR] 未预期的异常: {type(e).__name__}: {e}")
                    raise

            # ====================================================
            # 所有重试都失败：抛出最后的异常
            # ====================================================
            log(f"[ERROR] 所有重试尝试均失败")
            raise last_exception

        return wrapper

    return decorator


# ============================================================
# LLM调用专用重试器
# ============================================================

def llm_call_with_retry(
    llm_func: Callable,
    *args,
    max_retries: int = 2,
    **kwargs
) -> Any:
    """
    LLM调用的专用重试包装器

    自动识别常见的LLM调用错误类型

    Args:
        llm_func: LLM调用函数
        max_retries: 最大重试次数
        *args, **kwargs: 传递给llm_func的参数

    Returns:
        LLM返回结果

    Raises:
        Exception: 重试失败后抛出原始异常
    """
    last_exception = None

    for attempt in range(max_retries + 1):
        try:
            result = llm_func(*args, **kwargs)

            if attempt > 0:
                log(f"[LLM重试成功] 第{attempt}次重试后成功")

            return result

        except ConnectionError as e:
            # 网络连接错误 - 可重试
            last_exception = e
            if attempt < max_retries:
                delay = 1.0 * (2 ** attempt)
                log(f"[WARNING] LLM连接错误，{delay:.1f}秒后重试: {e}")
                time.sleep(delay)
            else:
                log(f"[ERROR] LLM连接错误，重试失败")

        except TimeoutError as e:
            # 超时错误 - 可重试
            last_exception = e
            if attempt < max_retries:
                delay = 1.0 * (2 ** attempt)
                log(f"[WARNING] LLM超时，{delay:.1f}秒后重试: {e}")
                time.sleep(delay)
            else:
                log(f"[ERROR] LLM超时，重试失败")

        except Exception as e:
            # 检查错误消息判断是否可重试
            error_msg = str(e).lower()
            error_type = type(e).__name__

            # 可重试的错误类型
            if any(keyword in error_msg for keyword in [
                "connection", "timeout", "network", "temporary",
                "连接", "超时", "网络", "临时"
            ]):
                last_exception = e
                if attempt < max_retries:
                    delay = 1.0 * (2 ** attempt)
                    log(f"[WARNING] LLM临时错误({error_type})，{delay:.1f}秒后重试: {e}")
                    time.sleep(delay)
                else:
                    log(f"[ERROR] LLM临时错误，重试失败")
            else:
                # 不可重试的错误（API错误、参数错误等）
                log(f"[ERROR] LLM API错误({error_type}): {e}")
                raise

    # 所有重试失败
    log(f"[ERROR] LLM调用重试{max_retries}次后仍失败")
    raise last_exception


# ============================================================
# 使用示例
# ============================================================

if __name__ == "__main__":
    """测试代码"""

    # 测试1: 基本重试功能
    print("=" * 60)
    print("测试1: 基本重试功能")
    print("=" * 60)

    call_count = 0

    @retry_with_fallback(max_retries=2, initial_delay=0.5)
    def test_retry_success():
        """前两次失败，第三次成功"""
        global call_count
        call_count += 1
        print(f"尝试调用 (第{call_count}次)")

        if call_count < 3:
            raise ConnectionError("模拟网络错误")
        return "成功"

    try:
        result = test_retry_success()
        print(f"结果: {result}\n")
    except Exception as e:
        print(f"失败: {e}\n")

    # 测试2: 不可重试错误
    print("=" * 60)
    print("测试2: 不可重试错误")
    print("=" * 60)

    @retry_with_fallback(max_retries=3)
    def test_non_retryable():
        raise ValueError("参数错误")

    try:
        result = test_non_retryable()
        print(f"结果: {result}\n")
    except Exception as e:
        print(f"预期失败: {e}\n")

    # 测试3: 达到最大重试次数
    print("=" * 60)
    print("测试3: 达到最大重试次数")
    print("=" * 60)

    call_count = 0

    @retry_with_fallback(max_retries=2, initial_delay=0.5)
    def test_max_retries():
        global call_count
        call_count += 1
        print(f"尝试调用 (第{call_count}次)")
        raise ConnectionError("持续失败")

    try:
        result = test_max_retries()
        print(f"结果: {result}\n")
    except Exception as e:
        print(f"预期失败: {e}\n")

    print("=" * 60)
    print("测试完成")
    print("=" * 60)
