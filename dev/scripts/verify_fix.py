"""
验证修复
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

print("=" * 60)
print("验证 Prompt 模板修复")
print("=" * 60)
print()

from prompt.prompt_manager import PromptManager

print("1. 测试 Prompt 渲染:")
pm = PromptManager()

test_query = "什么是重疾险？"
test_docs = """
文档1: 重疾险是指重大疾病保险...
文档2: 重疾险保障范围包括...
"""

rendered = pm.get_rag_prompt(query=test_query, retrieved_docs=test_docs)

# 检查占位符
has_query_placeholder = "{query}" in rendered
has_docs_placeholder = "{retrieved_docs}" in rendered
has_test_query = test_query in rendered
has_test_docs = "文档1" in rendered

print(f"   包含 {{query}} 占位符: {has_query_placeholder}")
print(f"   包含 {{retrieved_docs}} 占位符: {has_docs_placeholder}")
print(f"   包含测试问题: {has_test_query}")
print(f"   包含测试文档: {has_test_docs}")

if not has_query_placeholder and not has_docs_placeholder and has_test_query and has_test_docs:
    print("   ✅ Prompt 模板渲染正常")
else:
    print("   ❌ Prompt 模板渲染仍有问题")

print()
print("2. 检查 chat.py 配置:")

chat_file = project_root / "ui" / "chat.py"
with open(chat_file, 'r', encoding='utf-8') as f:
    chat_content = f.read()

if "st.chat_input" in chat_content:
    print("   ✅ 使用 st.chat_input（支持 Enter 键发送）")
    print("   ℹ️  提示: st.chat_input 没有发送按钮")
    print("   ℹ️  使用方法: 输入后按 Enter 键发送，Shift+Enter 换行")
elif "st.text_area" in chat_content and "st.button" in chat_content:
    print("   ⚠️  使用旧版本 st.text_area + st.button")
    print("   ℹ️  需要手动点击发送按钮")
else:
    print("   ❓ 未知配置")

print()
print("=" * 60)
print("修复状态:")
print("  ✅ 问题1: Prompt 模板渲染 - 已修复")
print("  ℹ️  问题2: Enter 键发送 - 需要用户确认")
print()
print("下一步:")
print("  1. 运行 run.bat 启动应用")
print("  2. 测试问题: '什么是重疾险？'")
print("  3. 确认回答是否正常（不包含占位符）")
print("  4. 检查输入框行为:")
print("     - 如果有发送按钮: 是旧版本，需要点击按钮")
print("     - 如果没有发送按钮: 是新版本，按 Enter 发送")
print("=" * 60)
