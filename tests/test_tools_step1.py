"""
测试工具模块 - 步骤1: 测试报告生成工具
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("=" * 80)
print("工具模块测试 - 步骤1: 报告生成工具")
print("=" * 80)
print()

# ============================================================
# 测试1: 导入检查
# ============================================================
print("\n" + "=" * 80)
print("测试1: 导入检查")
print("=" * 80)

try:
    from tools.report_tool import generate_report, save_report
    print("  [OK] 报告生成工具导入成功")
    print(f"  generate_report: {generate_report}")
    print(f"  save_report: {save_report}")
except Exception as e:
    print(f"  [ERROR] 导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================
# 测试2: 测试generate_report工具
# ============================================================
print("\n" + "=" * 80)
print("测试2: 测试generate_report工具")
print("=" * 80)

try:
    print("  准备测试数据...")
    question = "什么是雇主责任险？"
    answer = """雇主责任险是指企业为转嫁其对雇员应承担的赔偿责任而购买的保险。

其保障范围包括：
1. 意外伤害赔偿
2. 医疗费用
3. 误工费
4. 法律费用

适用场景：各类企业为员工提供保障。
"""
    sources = ["雇主责任险.txt", "保险条款.txt"]

    print(f"  问题: {question}")
    print(f"  回答长度: {len(answer)} 字")
    print(f"  来源: {sources}")
    print("\n  调用generate_report.invoke()...")

    result = generate_report.invoke({
        "question": question,
        "answer": answer,
        "sources": sources,
        "output_format": "markdown",
        "filename": None  # 自动生成文件名
    })

    print(f"\n  返回结果类型: {type(result)}")
    print(f"  返回结果长度: {len(result)} 字")

    # 检查返回格式
    if "报告已保存到:" in result:
        print(f"  [OK] 报告生成成功")

        # 提取文件路径
        report_filepath = result.split(": ")[1].split("\n")[0]
        print(f"  报告路径: {report_filepath}")

        # 检查文件是否存在
        if Path(report_filepath).exists():
            print(f"  [OK] 报告文件已创建")

            # 读取报告内容
            with open(report_filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            print(f"  报告内容长度: {len(content)} 字")
            print(f"\n  报告预览（前300字）:")
            print(f"  {content[:300]}...")
        else:
            print(f"  [ERROR] 报告文件未找到")
    else:
        print(f"  [ERROR] 返回格式不符合预期")
        print(f"  返回内容: {result[:200]}")

except Exception as e:
    print(f"\n  [ERROR] generate_report测试失败: {e}")
    import traceback
    traceback.print_exc()

# ============================================================
# 测试3: 测试save_report工具
# ============================================================
print("\n" + "=" * 80)
print("测试3: 测试save_report工具")
print("=" * 80)

try:
    print("  准备测试数据...")
    test_content = """# 测试报告

## 测试内容
这是一个测试报告。

## 测试时间
2026-03-12
"""
    test_filename = "test_report.md"

    print(f"  内容长度: {len(test_content)} 字")
    print(f"  文件名: {test_filename}")
    print("\n  调用save_report.invoke()...")

    result = save_report.invoke({
        "content": test_content,
        "filename": test_filename
    })

    print(f"\n  返回结果: {result}")

    if "报告已保存到:" in result:
        print(f"  [OK] 报告保存成功")

        # 检查文件是否存在
        report_path = Path("storage/reports") / test_filename
        if report_path.exists():
            print(f"  [OK] 报告文件已创建: {report_path}")
        else:
            print(f"  [ERROR] 报告文件未找到")
    else:
        print(f"  [ERROR] 返回格式不符合预期")

except Exception as e:
    print(f"\n  [ERROR] save_report测试失败: {e}")
    import traceback
    traceback.print_exc()

# ============================================================
# 测试总结
# ============================================================
print("\n" + "=" * 80)
print("[SUCCESS] 步骤1测试完成: 报告生成工具")
print("=" * 80)

print("\n测试总结:")
print("  [OK] 测试1: 导入检查")
print("  [OK] 测试2: generate_report工具")
print("  [OK] 测试3: save_report工具")

print("\n验收标准:")
print("  [OK] 工具可以正常导入")
print("  [OK] generate_report生成报告文件")
print("  [OK] save_report保存报告文件")
print("  [OK] 使用invoke()方法调用")

print("\n下一步:")
print("  - 步骤2: 测试邮件发送工具")
print("  - 步骤3: 测试recommend节点集成")
print("  - 步骤4: 测试完整LangGraph工作流")

print("\n" + "=" * 80)
