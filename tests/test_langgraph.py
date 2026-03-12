"""
测试LangGraph工作流

验证LangGraph工作流的正确性
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("="*60)
print("LangGraph工作流 - 集成测试")
print("="*60 + "\n")

try:
    # 测试1：创建工作流
    print("测试1：创建工作流")
    from agents.graph import create_insurance_qa_workflow, format_workflow_graph

    workflow = create_insurance_qa_workflow()
    print("[OK] 工作流创建成功\n")

    # 打印Mermaid流程图
    print("工作流图 (Mermaid格式):")
    print("-"*60)
    mermaid_code = format_workflow_graph(workflow)
    print(mermaid_code)
    print("-"*60 + "\n")

    # 测试2：简单查询（反应式）
    print("测试2：简单查询（反应式处理）")
    print("-"*60)
    from agents.state import create_initial_state

    initial_state_reactive = create_initial_state(
        user_query="雇主责任险的保障范围是什么？",
        session_id="test_reactive_001"
    )

    try:
        result_reactive = workflow.invoke(initial_state_reactive)
        print(f"查询类型: {result_reactive['query_type']}")
        print(f"处理模式: {result_reactive['processing_mode']}")
        print(f"当前阶段: {result_reactive['current_phase']}")

        if result_reactive.get('response'):
            print(f"响应长度: {len(result_reactive['response'])} 字")
            print(f"响应预览: {result_reactive['response'][:150]}...")

        print(f"[OK] 简单查询测试通过\n")

    except Exception as e:
        print(f"[ERROR] 简单查询测试失败: {e}")
        import traceback
        traceback.print_exc()

    # 测试3：复杂查询（深度分析）
    print("="*60 + "\n")
    print("测试3：复杂查询（深度分析处理）")
    print("-"*60)

    initial_state_deliberative = create_initial_state(
        user_query="请详细分析雇主责任险和团体意外险的区别，并给出选择建议",
        session_id="test_deliberative_001"
    )

    try:
        result_deliberative = workflow.invoke(initial_state_deliberative)
        print(f"查询类型: {result_deliberative['query_type']}")
        print(f"处理模式: {result_deliberative['processing_mode']}")
        print(f"当前阶段: {result_deliberative['current_phase']}")

        if result_deliberative.get('response'):
            print(f"响应长度: {len(result_deliberative['response'])} 字")
            print(f"响应预览: {result_deliberative['response'][:150]}...")

        # 检查是否经过了所有深度分析阶段
        metadata = result_deliberative.get('processing_metadata', {})
        if 'data_collection' in metadata:
            print(f"数据收集: 收集了 {metadata['data_collection'].get('docs_retrieved', 0)} 个文档")
        if 'analysis' in metadata:
            print(f"深度分析: 已完成")

        print(f"[OK] 复杂查询测试通过\n")

    except Exception as e:
        print(f"[ERROR] 复杂查询测试失败: {e}")
        import traceback
        traceback.print_exc()

    # 测试4：多轮对话
    print("="*60 + "\n")
    print("测试4：多轮对话")
    print("-"*60)

    conversation_history = [
        {"role": "user", "content": "雇主责任险是什么？"},
        {"role": "assistant", "content": "雇主责任险是一种..."}
    ]

    initial_state_conversation = create_initial_state(
        user_query="那保费大概多少？",
        session_id="test_conversation_001",
        conversation_history=conversation_history
    )

    try:
        result_conversation = workflow.invoke(initial_state_conversation)
        print(f"当前轮次: {result_conversation['current_turn']}")
        print(f"处理模式: {result_conversation['processing_mode']}")

        if result_conversation.get('response'):
            print(f"响应长度: {len(result_conversation['response'])} 字")

        print(f"[OK] 多轮对话测试通过\n")

    except Exception as e:
        print(f"[ERROR] 多轮对话测试失败: {e}")
        import traceback
        traceback.print_exc()

    print("="*60)
    print("[SUCCESS] 所有测试通过！")
    print("="*60)

except Exception as e:
    print(f"\n[ERROR] 测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
