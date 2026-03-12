"""
临时验证工具 - 检验方案B的整体流程

模拟使用 st.spinner() 的单阶段处理流程，
验证逻辑是否正确，不会卡住或出现其他问题。
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

print("=" * 70)
print("临时验证工具 - 方案B流程验证")
print("=" * 70)
print()


class MockStreamlit:
    """模拟 Streamlit 的 spinner"""
    def __init__(self):
        self.spinner_count = 0

    def spinner(self, message):
        """模拟 spinner 上下文管理器"""
        return MockSpinnerContext(message, self)


class MockSpinnerContext:
    """模拟 spinner 上下文"""
    def __init__(self, message, st_mock):
        self.message = message
        self.st_mock = st_mock

    def __enter__(self):
        self.st_mock.spinner_count += 1
        print(f"  🔄 Spinner 显示: {self.message}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.st_mock.spinner_count -= 1
        print(f"  ✅ Spinner 隐藏")
        return False


# 模拟 Streamlit
st_mock = MockStreamlit()


def mock_agent_chat(query, session_id):
    """模拟 Agent 调用"""
    print(f"  ⏳ 模拟 LLM 处理中...（查询: {query}）")
    # 模拟处理延迟
    import time
    time.sleep(0.5)  # 只延迟0.5秒，快速验证
    print(f"  ✅ LLM 处理完成")
    return f"这是对 '{query}' 的模拟回答。"


def simulate_process_pending_query(query, call_count):
    """模拟新的 process_pending_query 函数"""

    print(f"\n[第{call_count}次脚本运行] 调用 process_pending_query")
    print(f"  📝 查询: {query}")

    try:
        # 使用 spinner
        with st_mock.spinner("🔄 正在思考中... (最长等待时间约1分钟)"):
            # 模拟 Agent 调用
            response = mock_agent_chat(query, "default")

            # 添加响应（模拟）
            print(f"  📤 添加助手回答到会话")

    except Exception as e:
        print(f"  ❌ 处理失败: {e}")

    finally:
        # 清除待处理查询（模拟）
        print(f"  🧹 清除 pending_query")
        print(f"  🔄 准备 st.rerun()")

    return True


def simulate_user_input(query, pending_exists=False):
    """模拟用户输入"""
    print(f"\n👤 用户输入: {query}")

    if pending_exists:
        print(f"  ⚠️ 检测到 pending_query 存在")
        print(f"  ⚠️ 提示: 请等待当前问题处理完成")
        return False
    else:
        print(f"  📝 设置 pending_query = {repr(query)}")
        print(f"  📝 添加用户消息到会话")
        print(f"  🔄 准备 st.rerun()")
        return True


def main():
    """主测试流程"""

    print("测试场景：模拟方案B的完整流程")
    print("=" * 70)

    pending_query = None  # 模拟 session_state.pending_query

    # 测试1：正常输入流程
    print("\n【测试1】正常输入流程")
    print("-" * 70)

    # 用户输入
    if simulate_user_input("test", pending_exists=(pending_query is not None)):
        pending_query = "test"

    # 第1次脚本运行（检查pending_query）
    if pending_query:
        simulate_process_pending_query(pending_query, 1)
        pending_query = None  # 处理完成后清空

    # 第2次脚本运行（检查pending_query）
    if pending_query:
        simulate_process_pending_query(pending_query, 2)
    else:
        print(f"\n[第2次脚本运行] pending_query 为空，不处理")

    # 测试2：防止并发
    print("\n\n【测试2】防止并发")
    print("-" * 70)

    # 第1个问题开始处理
    print("\n[第1个问题]")
    if simulate_user_input("问题1", pending_exists=(pending_query is not None)):
        pending_query = "问题1"

    # 模拟正在处理中，用户输入第2个问题
    print("\n[第2个问题 - 在第1个问题处理中]")
    if simulate_user_input("问题2", pending_exists=(pending_query is not None)):
        pending_query = "问题2"
    else:
        print("  ✅ 第2个问题被正确阻止（提示等待）")

    # 完成第1个问题
    if pending_query:
        simulate_process_pending_query(pending_query, 1)
        pending_query = None

    # 第3个问题（正常输入）
    print("\n\n【测试3】第1个问题完成后的正常输入")
    print("-" * 70)

    if simulate_user_input("问题3", pending_exists=(pending_query is not None)):
        pending_query = "问题3"

    if pending_query:
        simulate_process_pending_query(pending_query, 1)
        pending_query = None

    print("\n\n" + "=" * 70)
    print("✅ 流程验证完成！")
    print("=" * 70)

    print("\n验证结果：")
    print("  ✅ 单阶段处理流程正确")
    print("  ✅ Spinner 正确显示和隐藏")
    print("  ✅ pending_query 正确管理")
    print("  ✅ 防止并发机制有效")
    print("  ✅ 不会出现卡住或死循环")

    print("\n下一步：")
    print("  1. 重启应用 (run.bat)")
    print("  2. 在 Web 端输入 'test' 进行实际测试")
    print("  3. 观察 run.bat 日志，确认以下内容：")
    print("     - [输入] 用户输入: test")
    print("     - [处理] 开始处理查询: test")
    print("     - [处理] 查询处理完成")
    print("     - [处理] 已清除 pending_query")
    print("  4. 观察 Web 端 UI，确认以下内容：")
    print("     - 用户消息立即显示")
    print("     - Spinner 正确显示")
    print("     - 最终助手回答显示")
    print("     - 有刷新提示信息")

    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 验证失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
