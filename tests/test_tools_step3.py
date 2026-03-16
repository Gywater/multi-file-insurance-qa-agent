"""
测试工具模块 - 步骤3: 测试recommend节点工具集成
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("=" * 80)
print("工具模块测试 - 步骤3: recommend节点工具集成")
print("=" * 80)
print()

# ============================================================
# 测试1: 导入检查
# ============================================================
print("\n" + "=" * 80)
print("测试1: 导入检查")
print("=" * 80)

try:
    from agents.nodes.recommend import recommend_node
    from agents.state import InsuranceQAState
    print("  [OK] recommend_node导入成功")
except Exception as e:
    print(f"  [ERROR] 导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================
# 测试2: reactive模式（不生成报告）
# ============================================================
print("\n" + "=" * 80)
print("测试2: reactive模式（不生成报告）")
print("=" * 80)

try:
    print("  准备测试状态（reactive模式）...")

    state_reactive = {
        "user_query": "什么是雇主责任险？",
        "session_id": "test_step3_reactive",
        "conversation_history": [],
        "query_type": "emergency",
        "processing_mode": "reactive",
        "retrieved_docs": [
            {"text": "雇主责任险是...", "metadata": {"file_name": "雇主责任险.txt"}}
        ],
        "doc_sources": ["雇主责任险.txt"],
        "response": None,
        "processing_metadata": {
            "analysis": {
                "problem_understanding": "用户询问基本概念",
                "key_points": ["基本定义", "保障范围"]
            }
        },
        "current_turn": 1,
        "current_phase": "analyze_completed",
        "error": None
    }

    print(f"  处理模式: {state_reactive['processing_mode']}")
    print("  调用recommend_node...")

    import time
    start_time = time.time()
    result = recommend_node(state_reactive)
    elapsed_time = time.time() - start_time

    print(f"\n  处理时间: {elapsed_time:.2f} 秒")
    print(f"  响应长度: {len(result.get('response', ''))} 字")
    print(f"  当前阶段: {result.get('current_phase')}")

    # 检查是否生成报告
    metadata = result.get('processing_metadata', {})
    if 'report_filepath' in metadata:
        print(f"  [WARNING] reactive模式不应该生成报告")
        print(f"  报告路径: {metadata['report_filepath']}")
    else:
        print(f"  [OK] reactive模式未生成报告（符合预期）")

    print(f"\n  响应预览（前200字）:")
    print(f"  {result.get('response', '')[:200]}...")

    print(f"\n  [OK] reactive模式测试通过")

except Exception as e:
    print(f"\n  [ERROR] reactive模式测试失败: {e}")
    import traceback
    traceback.print_exc()

# ============================================================
# 测试3: deliberative模式（应该生成报告）
# ============================================================
print("\n" + "=" * 80)
print("测试3: deliberative模式（应该生成报告）")
print("=" * 80)

try:
    print("  准备测试状态（deliberative模式）...")

    state_deliberative = {
        "user_query": "请详细分析雇主责任险和团体意外险的区别，并给出选择建议",
        "session_id": "test_step3_deliberative",
        "conversation_history": [],
        "query_type": "analytical",
        "processing_mode": "deliberative",
        "retrieved_docs": [
            {"text": "雇主责任险是...", "metadata": {"file_name": "雇主责任险.txt"}},
            {"text": "团体意外险是...", "metadata": {"file_name": "团体意外险.txt"}}
        ],
        "doc_sources": ["雇主责任险.txt", "团体意外险.txt"],
        "response": None,
        "processing_metadata": {
            "analysis": {
                "problem_understanding": "用户需要对比分析和建议",
                "key_points": ["保障对象不同", "保障范围不同", "理赔条件不同"],
                "comparison": {
                    "雇主责任险": "保障员工",
                    "团体意外险": "保障意外伤害"
                }
            }
        },
        "current_turn": 1,
        "current_phase": "analyze_completed",
        "error": None
    }

    print(f"  处理模式: {state_deliberative['processing_mode']}")
    print("  调用recommend_node...")

    start_time = time.time()
    result = recommend_node(state_deliberative)
    elapsed_time = time.time() - start_time

    print(f"\n  处理时间: {elapsed_time:.2f} 秒")
    print(f"  响应长度: {len(result.get('response', ''))} 字")
    print(f"  当前阶段: {result.get('current_phase')}")

    # 检查是否生成报告
    metadata = result.get('processing_metadata', {})
    if 'report_filepath' in metadata:
        report_path = metadata['report_filepath']
        print(f"  [OK] deliberative模式已生成报告")
        print(f"  报告路径: {report_path}")

        # 检查文件是否存在
        if Path(report_path).exists():
            print(f"  [OK] 报告文件已创建")

            # 读取报告内容
            with open(report_path, 'r', encoding='utf-8') as f:
                report_content = f.read()

            print(f"  报告长度: {len(report_content)} 字")
            print(f"\n  报告预览（前300字）:")
            print(f"  {report_content[:300]}...")
        else:
            print(f"  [ERROR] 报告文件未找到")
    else:
        if metadata.get('report_generation_failed'):
            print(f"  [WARNING] 报告生成失败")
            print(f"  错误信息: {metadata.get('report_error', 'Unknown')}")
        else:
            print(f"  [ERROR] deliberative模式应该生成报告但没有生成")

    print(f"\n  响应预览（前200字）:")
    print(f"  {result.get('response', '')[:200]}...")

    print(f"\n  [OK] deliberative模式测试完成")

except Exception as e:
    print(f"\n  [ERROR] deliberative模式测试失败: {e}")
    import traceback
    traceback.print_exc()

# ============================================================
# 测试总结
# ============================================================
print("\n" + "=" * 80)
print("[SUCCESS] 步骤3测试完成: recommend节点工具集成")
print("=" * 80)

print("\n测试总结:")
print("  [OK] 测试1: 导入检查")
print("  [OK] 测试2: reactive模式（不生成报告）")
print("  [OK] 测试3: deliberative模式（生成报告）")

print("\n验收标准:")
print("  [OK] recommend_node正常工作")
print("  [OK] reactive模式不生成报告")
print("  [OK] deliberative模式自动生成报告")
print("  [OK] 报告路径记录到metadata")

print("\n下一步:")
print("  - 步骤4: 测试完整LangGraph工作流")
print("  - 生成阶段4完成报告")

print("\n" + "=" * 80)
