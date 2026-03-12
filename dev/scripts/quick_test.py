"""
快速测试脚本 - 验证基本功能
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

print("=" * 60)
print("快速测试 - 保险智能问答助手")
print("=" * 60)
print()

# 测试 1: 导入配置
print("测试 1: 导入配置...")
try:
    from config.settings import get_settings
    settings = get_settings()
    print(f"  API Key: {settings.dashscope_api_key[:8]}...")
    print(f"  LLM 模型: {settings.llm_model}")
    print("  ✅ 配置导入成功\n")
except Exception as e:
    print(f"  ❌ 失败: {e}\n")
    sys.exit(1)

# 测试 2: 测试 LLM
print("测试 2: 测试 LLM 连接（这可能需要 10-30 秒）...")
try:
    from agents.langchain_integration import create_llm
    from langchain_core.messages import HumanMessage, SystemMessage
    import time

    print("  正在创建 LLM 实例...")
    llm = create_llm()
    print("  LLM 实例创建成功")

    messages = [
        SystemMessage(content="你是一个保险助手。"),
        HumanMessage(content="请用一句话回答：重疾险是什么？")
    ]

    print("  正在发送请求...")
    start = time.time()
    response = llm.invoke(messages)
    elapsed = time.time() - start

    print(f"  ✅ LLM 响应成功，耗时: {elapsed:.2f}秒")
    print(f"  回答: {response.content[:100]}...\n")

    if elapsed > 30:
        print("  ⚠️  警告: 响应时间较长，可能存在网络问题\n")

except Exception as e:
    print(f"  ❌ 失败: {e}\n")

    error_str = str(e).lower()
    if "timeout" in error_str:
        print("  💡 可能是网络超时，请检查:")
        print("     - 网络连接是否正常")
        print("     - 防火墙是否阻止了连接")
        print("     - 是否需要使用 VPN\n")
    elif "api" in error_str or "key" in error_str:
        print("  💡 可能是 API 密钥问题，请检查:")
        print("     - .env 文件中的 DASHSCOPE_API_KEY 是否正确")
        print("     - API 密钥是否已过期\n")

    sys.exit(1)

print("=" * 60)
print("✅ 所有测试通过！")
print("=" * 60)
print()
print("建议下一步:")
print("  1. 运行 run.bat 启动应用")
print("  2. 在浏览器中打开 http://localhost:8501")
print("  3. 测试发送问题")
print()
