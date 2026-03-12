"""
调试 Prompt 模板加载
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

print("=" * 60)
print("Prompt 模板调试工具")
print("=" * 60)
print()

try:
    from prompt.prompt_manager import PromptManager

    print("1. 创建 PromptManager...")
    pm = PromptManager()
    print("   ✅ PromptManager 创建成功")

    print()
    print("2. 列出所有模板:")
    templates = pm.list_templates()
    for template_name in templates:
        print(f"   - {template_name}")

    print()
    print("3. 检查 rag_retrieval 模板:")
    template_info = pm.get_template_info("rag_retrieval")
    print(f"   名称: {template_info['name']}")
    print(f"   版本: {template_info['version']}")
    print(f"   描述: {template_info['description']}")

    print()
    print("4. 测试模板渲染:")
    test_query = "什么是重疾险？"
    test_docs = """
    文档1: 重疾险是指重大疾病保险...
    文档2: 重疾险保障范围包括...
    """

    try:
        rendered = pm.get_rag_prompt(
            query=test_query,
            retrieved_docs=test_docs
        )
        print("   ✅ 模板渲染成功")

        # 检查是否包含占位符
        if "{query}" in rendered or "{retrieved_docs}" in rendered:
            print("   ❌ 错误: 渲染后的模板仍包含占位符！")
            print()
            print("   渲染后的内容（前500字符）:")
            print("   " + rendered[:500])
        else:
            print("   ✅ 占位符已正确替换")

            # 检查是否包含测试数据
            if test_query in rendered and "文档1" in rendered:
                print("   ✅ 测试数据已正确插入")
            else:
                print("   ⚠️ 警告: 测试数据可能未正确插入")

    except Exception as e:
        print(f"   ❌ 模板渲染失败: {e}")
        import traceback
        traceback.print_exc()

    print()
    print("5. 检查 _jinja_templates:")
    print(f"   _jinja_templates 键数量: {len(pm._jinja_templates)}")
    for key in pm._jinja_templates.keys():
        print(f"   - {key}")

    if "rag_retrieval" not in pm._jinja_templates:
        print("   ❌ 'rag_retrieval' 不在 _jinja_templates 中！")
    else:
        print("   ✅ 'rag_retrieval' 已在 _jinja_templates 中")

    print()
    print("6. 检查原始模板数据:")
    template_data = pm.get_template("rag_retrieval")
    if "template" in template_data:
        print(f"   ✅ 原始模板存在，长度: {len(template_data['template'])} 字符")
        print()
        print("   原始模板内容（前200字符）:")
        print("   " + template_data['template'][:200])
    else:
        print("   ❌ 原始模板中没有 'template' 字段！")
        print(f"   可用字段: {list(template_data.keys())}")

except Exception as e:
    print(f"❌ 调试失败: {e}")
    import traceback
    traceback.print_exc()

print()
print("=" * 60)
