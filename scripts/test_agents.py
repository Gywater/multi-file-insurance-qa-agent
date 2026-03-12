"""
Agent 系统测试脚本

测试三层 Agent 架构的功能
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.settings import get_settings
from agents.langchain_integration import create_llm, create_agent_chain
from memory.conversation_memory import get_conversation_memory
from utils.logger import setup_logging, log

logger = setup_logging()


def test_llm_creation():
    """测试 LLM 创建"""
    log("\n" + "=" * 60)
    log("测试 1: LLM 创建")
    log("=" * 60)

    try:
        llm = create_llm()
        log(f"✅ LLM 创建成功")
        log(f"   模型类型: {type(llm)}")

        return True, llm

    except Exception as e:
        log(f"❌ LLM 创建失败: {e}")
        import traceback
        traceback.print_exc()
        return False, None


def test_conversation_memory():
    """测试对话记忆"""
    log("\n" + "=" * 60)
    log("测试 2: 对话记忆")
    log("=" * 60)

    try:
        memory = get_conversation_memory("test_session")

        # 添加测试对话
        memory.add_turn(
            user_input="你们有雇主责任险吗？",
            assistant_response="是的，我们有雇主责任险。它主要是为用人单位提供保障。"
        )

        memory.add_turn(
            user_input="那团体意外险呢？",
            assistant_response="团体意外险是为企业员工提供的意外伤害保障。"
        )

        # 获取记忆上下文
        context = memory.get_memory_context()

        log(f"✅ 对话记忆测试通过")
        log(f"   对话轮数: {context['total_turns']}")
        log(f"   记忆级别: {context['level']}")

        # 清理
        memory.clear()

        return True

    except Exception as e:
        log(f"❌ 对话记忆测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_agent_tools():
    """测试 Agent 工具"""
    log("\n" + "=" * 60)
    log("测试 3: Agent 工具")
    log("=" * 60)

    try:
        from agents.tools.retrieval_tool import get_retrieval_tool
        from agents.tools.email_tool import get_email_tool
        from agents.tools.report_tool import get_report_tool

        # 检索工具
        retrieval_tool = get_retrieval_tool()
        log(f"✅ 检索工具: {retrieval_tool.name}")

        # 测试检索
        result = retrieval_tool.retrieve("雇主责任险的保障范围", top_k=3)
        log(f"   检索结果长度: {len(result)} 字符")
        log(f"   预览: {result[:100]}...")

        # 邮件工具
        email_tool = get_email_tool()
        log(f"✅ 邮件工具: {email_tool.name}")

        # 报告工具
        report_tool = get_report_tool()
        log(f"✅ 报告工具: {report_tool.name}")

        return True

    except Exception as e:
        log(f"❌ Agent 工具测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_coordinator():
    """测试协调层"""
    log("\n" + "=" * 60)
    log("测试 4: 协调层")
    log("=" * 60)

    try:
        from agents.coordinator import Coordinator

        coordinator = Coordinator()

        # 测试不同复杂度的查询
        test_queries = [
            ("雇主责任险是什么？", "simple"),
            ("雇主责任险和团体意外险有什么区别？", "medium"),
            ("我们公司50人，应该买什么保险？", "complex")
        ]

        for query, expected_complexity in test_queries:
            evaluation = coordinator.evaluate_task(query)
            actual_complexity = evaluation.get("complexity")

            status = "✅" if actual_complexity == expected_complexity else "⚠️"
            log(f"{status} 查询: {query}")
            log(f"   预期复杂度: {expected_complexity}, 实际: {actual_complexity}")
            log(f"   任务类型: {evaluation.get('task_type')}")
            log(f"   处理策略: {evaluation.get('strategy')}")

        return True

    except Exception as e:
        log(f"❌ 协调层测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_agent_chain(llm):
    """测试 Agent 链"""
    log("\n" + "=" * 60)
    log("测试 5: Agent 链")
    log("=" * 60)

    try:
        agent_chain = create_agent_chain(llm=llm)
        log(f"✅ Agent 链创建成功")

        # 测试简单查询
        test_queries = [
            "雇主责任险的保障范围是什么？",
            "团体意外险包括哪些内容？",
        ]

        session_id = "test_agent_session"

        for query in test_queries:
            log(f"\n查询: {query}")
            log("-" * 40)

            result = agent_chain.invoke(query, session_id=session_id)

            answer = result.get("answer", "")
            layer = result.get("layer", "")
            turn_count = result.get("turn_count", 0)

            log(f"✅ 处理完成")
            log(f"   处理层: {layer}")
            log(f"   对话轮数: {turn_count}")
            log(f"   回答长度: {len(answer)} 字符")
            log(f"   回答预览: {answer[:150]}...")

        # 清理
        agent_chain.reset(session_id)

        return True

    except Exception as e:
        log(f"❌ Agent 链测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    logger = setup_logging()

    log("=" * 60)
    log("Agent 系统功能测试")
    log("=" * 60)

    results = []
    llm = None

    # 测试 1: LLM 创建
    success, llm = test_llm_creation()
    results.append(("LLM 创建", success))

    if not success:
        log("\n❌ LLM 创建失败，后续测试跳过")
        log("\n请检查:")
        log("  1. DashScope API Key 是否正确配置")
        log("  2. 网络连接是否正常")
        log("  3. langchain-community 是否已安装")
        return False

    # 测试 2: 对话记忆
    results.append(("对话记忆", test_conversation_memory()))

    # 测试 3: Agent 工具
    results.append(("Agent 工具", test_agent_tools()))

    # 测试 4: 协调层
    results.append(("协调层", test_coordinator()))

    # 测试 5: Agent 链（需要 LLM）
    if llm:
        results.append(("Agent 链", test_agent_chain(llm)))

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
        log("\n🎉 所有测试通过！Agent 系统工作正常。")
        log("\n下一步:")
        log("  1. 可以开始阶段 4: Streamlit 前端开发")
        log("  2. 或者继续优化 Agent 系统")
    else:
        log("\n⚠️  部分测试失败，请检查上述错误信息")

    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
