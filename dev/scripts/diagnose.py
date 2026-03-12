"""
诊断脚本 - 测试 LLM 连接

测试 LLM API 是否正常工作
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import time


def test_imports():
    """测试导入"""
    print("=" * 60)
    print("测试 1: 导入模块")
    print("=" * 60)

    try:
        from config.settings import get_settings
        print("✅ config.settings")

        from agents.langchain_integration import create_llm
        print("✅ agents.langchain_integration")

        from prompt.prompt_manager import get_prompt_manager
        print("✅ prompt.prompt_manager")

        from rag.retriever import retrieve_documents
        print("✅ rag.retriever")

        print("\n所有模块导入成功！\n")
        return True

    except Exception as e:
        print(f"\n❌ 导入失败: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_settings():
    """测试配置"""
    print("=" * 60)
    print("测试 2: 检查配置")
    print("=" * 60)

    try:
        from config.settings import get_settings
        settings = get_settings()

        # 检查 API 密钥
        if settings.dashscope_api_key:
            api_key_preview = settings.dashscope_api_key[:8] + "..."
            print(f"✅ DASHSCOPE_API_KEY: {api_key_preview}")
        else:
            print("❌ DASHSCOPE_API_KEY: 未设置")
            return False

        # 检查 Elasticsearch 配置
        print(f"✅ Elasticsearch: {settings.elasticsearch_host}")
        print(f"✅ Embedding 模型: {settings.embedding_model}")
        print(f"✅ LLM 模型: {settings.llm_model}")

        print("\n配置检查通过！\n")
        return True

    except Exception as e:
        print(f"\n❌ 配置检查失败: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_elasticsearch():
    """测试 Elasticsearch 连接"""
    print("=" * 60)
    print("测试 3: Elasticsearch 连接")
    print("=" * 60)

    try:
        from rag.elasticsearch_store import ElasticsearchStore
        from config.settings import get_settings

        settings = get_settings()

        es_store = ElasticsearchStore(
            index_name="insurance_docs",
            embedding_dim=settings.embedding_dims
        )

        # 测试连接
        if es_store.client.ping():
            print("✅ Elasticsearch 连接成功")

            # 获取索引统计
            stats = es_store.get_index_stats()
            print(f"✅ 索引名称: {stats['index_name']}")
            print(f"✅ 文档数量: {stats['total_docs']}")
            print(f"✅ 索引大小: {stats['total_size']} bytes")

            print("\nElasticsearch 测试通过！\n")
            return True
        else:
            print("❌ Elasticsearch 连接失败")
            return False

    except Exception as e:
        print(f"\n❌ Elasticsearch 测试失败: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_retrieval():
    """测试检索功能"""
    print("=" * 60)
    print("测试 4: 检索功能")
    print("=" * 60)

    try:
        from rag.retriever import retrieve_documents

        query = "什么是重疾险？"
        print(f"查询: {query}")

        start_time = time.time()
        docs = retrieve_documents(query, top_k=3)
        elapsed_time = time.time() - start_time

        print(f"✅ 检索完成，耗时: {elapsed_time:.2f}s")
        print(f"✅ 检索到 {len(docs)} 个文档")

        if docs:
            for i, doc in enumerate(docs[:2], 1):
                print(f"\n文档 {i}:")
                print(f"  来源: {doc.metadata.get('source', 'Unknown')}")
                print(f"  预览: {doc.page_content[:100]}...")

        print("\n检索功能测试通过！\n")
        return True

    except Exception as e:
        print(f"\n❌ 检索测试失败: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_llm():
    """测试 LLM 调用"""
    print("=" * 60)
    print("测试 5: LLM 调用")
    print("=" * 60)

    try:
        from agents.langchain_integration import create_llm
        from langchain_core.messages import HumanMessage, SystemMessage

        print("创建 LLM 实例...")
        llm = create_llm()
        print("✅ LLM 创建成功")

        # 简单测试
        messages = [
            SystemMessage(content="你是一个保险助手。"),
            HumanMessage(content="请用一句话介绍重疾险。")
        ]

        print("发送请求到 LLM API...")
        print("（这可能需要几秒钟）")

        start_time = time.time()
        response = llm.invoke(messages)
        elapsed_time = time.time() - start_time

        print(f"\n✅ LLM 响应成功，耗时: {elapsed_time:.2f}s")
        print(f"\n回答内容:\n{response.content}\n")

        if elapsed_time > 30:
            print("⚠️  警告: LLM 响应时间较长（>30秒），可能存在网络问题")

        print("\nLLM 测试通过！\n")
        return True

    except Exception as e:
        print(f"\n❌ LLM 测试失败: {e}\n")
        import traceback
        traceback.print_exc()

        # 提供诊断建议
        error_str = str(e).lower()
        if "timeout" in error_str or "timed out" in error_str:
            print("\n💡 建议:")
            print("  - 检查网络连接")
            print("  - 检查防火墙设置")
            print("  - 尝试使用 VPN")
        elif "connection" in error_str:
            print("\n💡 建议:")
            print("  - 检查网络连接")
            print("  - 检查 API 地址是否正确")
        elif "api" in error_str or "key" in error_str:
            print("\n💡 建议:")
            print("  - 检查 .env 文件中的 DASHSCOPE_API_KEY")
            print("  - 确认 API 密钥有效且未过期")

        return False


def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("保险智能问答助手 - 诊断工具")
    print("=" * 60 + "\n")

    results = []

    # 运行所有测试
    results.append(("导入模块", test_imports()))
    if results[-1][1]:  # 只有导入成功才继续
        results.append(("检查配置", test_settings()))
        results.append(("Elasticsearch", test_elasticsearch()))
        results.append(("检索功能", test_retrieval()))
        results.append(("LLM 调用", test_llm()))

    # 总结
    print("=" * 60)
    print("测试总结")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")

    print(f"\n通过: {passed}/{total}")

    if passed == total:
        print("\n🎉 所有测试通过！应用应该可以正常运行。")
        print("\n如果应用仍然卡住，请检查:")
        print("  1. 浏览器控制台是否有错误")
        print("  2. logs/app.log 文件中的日志")
        return 0
    else:
        print("\n⚠️  部分测试失败，请根据上述提示修复问题。")
        return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n测试被中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n诊断工具出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
