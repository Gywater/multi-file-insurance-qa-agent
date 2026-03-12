"""
Prompt 模板测试脚本

测试所有提示词模板的加载和格式化功能
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from prompt.prompt_manager import get_prompt_manager
from utils.logger import setup_logging, log


def test_template_loading():
    """测试模板加载"""
    log("\n" + "=" * 60)
    log("测试 1: 模板加载")
    log("=" * 60)

    try:
        manager = get_prompt_manager()
        templates = manager.list_templates()

        log(f"✅ 成功加载 {len(templates)} 个模板")
        log(f"\n可用模板:")
        for template_name in templates:
            info = manager.get_template_info(template_name)
            log(f"  - {info['name']} (v{info['version']})")
            log(f"    {info['description']}")

        return True

    except Exception as e:
        log(f"❌ 模板加载失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_system_prompt():
    """测试系统提示词"""
    log("\n" + "=" * 60)
    log("测试 2: 系统提示词")
    log("=" * 60)

    try:
        manager = get_prompt_manager()
        system_prompt = manager.get_system_prompt()

        log(f"✅ 系统提示词生成成功")
        log(f"提示词长度: {len(system_prompt)} 字符")
        log(f"\n前 200 字符预览:")
        log("-" * 40)
        log(system_prompt[:200] + "...")

        return True

    except Exception as e:
        log(f"❌ 系统提示词生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_rag_prompt():
    """测试 RAG 检索提示词"""
    log("\n" + "=" * 60)
    log("测试 3: RAG 检索提示词")
    log("=" * 60)

    try:
        manager = get_prompt_manager()

        # 模拟数据
        test_query = "雇主责任险的保障范围是什么？"
        test_docs = """
        --- 文档 1 ---
        来源: 2-雇主责任险.txt
        相似度: 0.8832
        内容: 雇主责任险的保障范围包括：死亡赔偿金、伤残赔偿金、医疗费用、误工费用等。

        --- 文档 2 ---
        来源: 2-雇主责任险.txt
        相似度: 0.8816
        内容: 雇主责任险可以承保职业性疾病，这是区别于意外险的重要特点。
        """

        rag_prompt = manager.get_rag_prompt(
            query=test_query,
            retrieved_docs=test_docs
        )

        log(f"✅ RAG 提示词生成成功")
        log(f"用户问题: {test_query}")
        log(f"提示词长度: {len(rag_prompt)} 字符")
        log(f"\n前 300 字符预览:")
        log("-" * 40)
        log(rag_prompt[:300] + "...")

        return True

    except Exception as e:
        log(f"❌ RAG 提示词生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_memory_summary_prompt():
    """测试对话摘要提示词"""
    log("\n" + "=" * 60)
    log("测试 4: 对话摘要提示词")
    log("=" * 60)

    try:
        manager = get_prompt_manager()

        test_history = """
        用户: 你们有雇主责任险吗？
        助手: 是的，我们有雇主责任险。它主要是为用人单位提供保障，涵盖员工在工作期间发生的意外伤害和职业病。
        用户: 那团体意外险呢？
        助手: 团体意外险是为企业员工提供的意外伤害保障，保障范围包括意外身故、伤残和医疗费用。
        用户: 这两个有什么区别？
        """

        summary_prompt = manager.get_memory_summary_prompt(
            conversation_history=test_history
        )

        log(f"✅ 对话摘要提示词生成成功")
        log(f"对话轮数: 3 轮")
        log(f"提示词长度: {len(summary_prompt)} 字符")
        log(f"\n前 300 字符预览:")
        log("-" * 40)
        log(summary_prompt[:300] + "...")

        return True

    except Exception as e:
        log(f"❌ 对话摘要提示词生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_context_aware_prompt():
    """测试上下文感知提示词"""
    log("\n" + "=" * 60)
    log("测试 5: 上下文感知提示词")
    log("=" * 60)

    try:
        manager = get_prompt_manager()

        test_query = "那理赔呢？"
        test_summary = "用户询问了雇主责任险和团体意外险的区别"
        test_recent = """
        用户: 这两个有什么区别？
        助手: 雇主责任险主要保障工作期间的意外和职业病，团体意外险保障所有意外。
        """

        context_prompt = manager.get_context_aware_prompt(
            current_query=test_query,
            conversation_summary=test_summary,
            recent_conversation=test_recent,
            recent_rounds=5
        )

        log(f"✅ 上下文感知提示词生成成功")
        log(f"当前问题: {test_query}")
        log(f"提示词长度: {len(context_prompt)} 字符")
        log(f"\n前 300 字符预览:")
        log("-" * 40)
        log(context_prompt[:300] + "...")

        return True

    except Exception as e:
        log(f"❌ 上下文感知提示词生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_agent_tools_prompt():
    """测试 Agent 工具提示词"""
    log("\n" + "=" * 60)
    log("测试 6: Agent 工具提示词")
    log("=" * 60)

    try:
        manager = get_prompt_manager()
        tools_prompt = manager.get_agent_tools_prompt()

        log(f"✅ Agent 工具提示词生成成功")
        log(f"提示词长度: {len(tools_prompt)} 字符")
        log(f"\n前 300 字符预览:")
        log("-" * 40)
        log(tools_prompt[:300] + "...")

        return True

    except Exception as e:
        log(f"❌ Agent 工具提示词生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_coordinator_prompt():
    """测试 Agent 协调器提示词"""
    log("\n" + "=" * 60)
    log("测试 7: Agent 协调器提示词")
    log("=" * 60)

    try:
        manager = get_prompt_manager()

        test_query = "我们公司 50 人，应该买什么保险？"
        test_context = "用户是第一次咨询，未提供其他信息"

        coordinator_prompt = manager.get_coordinator_prompt(
            user_query=test_query,
            conversation_context=test_context
        )

        log(f"✅ Agent 协调器提示词生成成功")
        log(f"用户问题: {test_query}")
        log(f"提示词长度: {len(coordinator_prompt)} 字符")
        log(f"\n前 300 字符预览:")
        log("-" * 40)
        log(coordinator_prompt[:300] + "...")

        return True

    except Exception as e:
        log(f"❌ Agent 协调器提示词生成失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    logger = setup_logging()

    log("=" * 60)
    log("Prompt 模板系统测试")
    log("=" * 60)

    results = []

    # 运行测试
    results.append(("模板加载", test_template_loading()))
    results.append(("系统提示词", test_system_prompt()))
    results.append(("RAG 检索提示词", test_rag_prompt()))
    results.append(("对话摘要提示词", test_memory_summary_prompt()))
    results.append(("上下文感知提示词", test_context_aware_prompt()))
    results.append(("Agent 工具提示词", test_agent_tools_prompt()))
    results.append(("Agent 协调器提示词", test_coordinator_prompt()))

    # 汇总结果
    log("\n" + "=" * 60)
    log("测试结果汇总")
    log("=" * 60)

    passed = 0
    failed = 0

    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        log(f"{name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1

    log("\n" + "=" * 60)
    log(f"总计: {passed} 项通过, {failed} 项失败")
    log("=" * 60)

    if failed == 0:
        log("\n🎉 所有测试通过！Prompt 模板系统工作正常。")
        log("\n下一步:")
        log("  1. 集成到 LangChain Agent 中")
        log("  2. 实现对话记忆管理")
        log("  3. 实现工具调用功能")
    else:
        log("\n⚠️  部分测试失败，请检查上述错误信息")

    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
