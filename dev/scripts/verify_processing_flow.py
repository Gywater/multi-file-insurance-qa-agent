"""
临时验证工具 - 检验整体处理流程是否顺利

模拟 process_pending_query 的两阶段执行流程，
不实际调用 LLM，快速验证状态转换。
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

print("=" * 70)
print("临时验证工具 - 检验处理流程")
print("=" * 70)
print()


class SessionState:
    """模拟 Streamlit 的 session_state"""
    def __init__(self):
        self.state = {}

    def get(self, key, default=None):
        return self.state.get(key, default)

    def __setitem__(self, key, value):
        self.state[key] = value
        print(f"  📝 设置状态: {key} = {repr(value)}")

    def __getitem__(self, key):
        return self.state.get(key)


# 模拟 session_state
st_session_state = SessionState()


def simulate_process_pending_query(query, call_count):
    """模拟 process_pending_query 的两阶段执行"""

    print(f"\n[第{call_count}次脚本运行] 调用 process_pending_query")

    # 检查当前处理阶段
    processing_stage = st_session_state.get("processing_stage")
    print(f"  🔍 processing_stage = {repr(processing_stage)}")

    if processing_stage == "starting":
        # ========== 第2次调用：执行实际的 LLM 处理 ==========

        # 检查是否允许处理
        allow_processing = st_session_state.get("allow_processing", False)
        print(f"  🔍 allow_processing = {allow_processing}")

        if not allow_processing:
            print(f"  ❌ 阻止重复调用（allow_processing=False）")
            return False  # 未执行处理

        print(f"  ✅ 第2次调用：执行 LLM 处理")

        # 立即清除允许处理标志
        st_session_state["allow_processing"] = False

        # 清除阶段标记
        st_session_state["processing_stage"] = None

        # 模拟 LLM 处理（不实际调用）
        print(f"  ⏳ 模拟 LLM 处理中...")
        print(f"  ✅ LLM 处理完成")

        # 添加回答（模拟）
        print(f"  📤 添加助手回答到会话")

        # 清除所有状态
        st_session_state["pending_query"] = None
        st_session_state["processing"] = False
        st_session_state["processing_stage"] = None
        st_session_state["allow_processing"] = None
        st_session_state["stop_requested"] = None

        print(f"  🧹 已清除所有状态")
        return True  # 执行成功

    else:
        # ========== 第1次调用：只设置状态并刷新 ==========
        print(f"  ✅ 第1次调用：设置状态并刷新")

        # 设置允许处理标志
        st_session_state["allow_processing"] = True

        # 设置处理状态
        st_session_state["processing"] = True
        st_session_state["processing_stage"] = "starting"

        print(f"  🔄 准备刷新（显示状态）")
        return False  # 未执行处理


def simulate_user_input(query):
    """模拟用户输入"""
    print(f"\n👤 用户输入: {query}")

    # 设置待处理查询
    st_session_state["pending_query"] = query
    st_session_state["stop_requested"] = False

    print(f"  📝 已设置 pending_query = {repr(query)}")
    print(f"  🔄 准备刷新")


def main():
    """主测试流程"""

    print("测试场景：模拟用户输入 'test'")
    print("=" * 70)

    # 初始化
    st_session_state["processing"] = False
    print("\n[初始状态] processing = False")

    # 模拟用户输入
    simulate_user_input("test")

    # 第1次脚本运行
    print("\n" + "=" * 70)
    print("[第1次脚本运行] 开始")
    result1 = simulate_process_pending_query("test", 1)

    if result1:
        print("\n✅ 第1次运行就执行了处理（异常）")
        return False

    print("\n[检查状态] 第1次运行后")
    print(f"  - processing = {st_session_state.get('processing')}")
    print(f"  - processing_stage = {repr(st_session_state.get('processing_stage'))}")
    print(f"  - allow_processing = {st_session_state.get('allow_processing')}")

    if st_session_state.get("processing") == True:
        print("\n✅ 应该显示 '正在思考中...'")

    # 第2次脚本运行
    print("\n" + "=" * 70)
    print("[第2次脚本运行] 开始（模拟 Streamlit 自动刷新）")
    result2 = simulate_process_pending_query("test", 2)

    if not result2:
        print("\n❌ 第2次运行没有执行处理（异常）")
        return False

    print("\n[检查状态] 第2次运行后")
    print(f"  - processing = {st_session_state.get('processing')}")
    print(f"  - processing_stage = {repr(st_session_state.get('processing_stage'))}")
    print(f"  - allow_processing = {st_session_state.get('allow_processing')}")
    print(f"  - pending_query = {repr(st_session_state.get('pending_query'))}")

    if st_session_state.get("processing") == False:
        print("\n✅ 应该不显示 '正在思考中...'")

    # 第3次脚本运行（验证不会重复调用）
    print("\n" + "=" * 70)
    print("[第3次脚本运行] 开始（验证不会重复调用）")

    # 模拟 pending_query 仍然存在的情况
    if st_session_state.get("pending_query"):
        result3 = simulate_process_pending_query("test", 3)

        if result3:
            print("\n❌ 第3次运行又执行了处理（异常）")
            return False
        else:
            print("\n✅ 第3次运行正确阻止了重复调用")
    else:
        print("\n✅ pending_query 已清空，不会调用 process_pending_query")

    print("\n" + "=" * 70)
    print("✅ 流程验证完成！")
    print("=" * 70)

    print("\n总结：")
    print("  ✅ 第1次调用：设置状态并刷新")
    print("  ✅ 第2次调用：执行处理并清空状态")
    print("  ✅ 第3次调用：正确阻止重复调用")
    print("  ✅ 状态转换正确，不会永久卡住")

    print("\n下一步：")
    print("  1. 重启应用 (run.bat)")
    print("  2. 在 Web 端输入 'test' 进行实际测试")
    print("  3. 观察 run.bat 日志，确认以下内容：")
    print("     - [诊断] 第1次调用：设置状态并刷新")
    print("     - [诊断] 第2次调用：执行 LLM 处理")
    print("     - [处理] 查询处理完成")
    print("  4. 观察 Web 端 UI，确认以下内容：")
    print("     - 用户消息立即显示")
    print("     - '正在思考中...' 显示")
    print("     - 停止按钮显示")
    print("     - 最终助手回答显示")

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
