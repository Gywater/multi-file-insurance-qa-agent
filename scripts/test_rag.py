"""
RAG 检索功能测试脚本

测试 RAG 检索系统的各项功能
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.settings import get_settings
from rag.embeddings import get_embedding_service
from rag.retriever import retrieve_documents, format_retrieved_docs
from utils.logger import setup_logging, log


def test_embedding():
    """测试 Embedding 功能"""
    log("\n" + "=" * 60)
    log("测试 1: Embedding 功能")
    log("=" * 60)

    try:
        embedding_service = get_embedding_service()
        test_text = "这是一个测试文本"

        log(f"测试文本: {test_text}")
        log(f"向量维度: {embedding_service.get_embedding_dimension()}")

        embedding = embedding_service.embed_query(test_text)
        log(f"✅ Embedding 成功，向量长度: {len(embedding)}")

        return True

    except Exception as e:
        log(f"❌ Embedding 测试失败: {e}")
        return False


def test_retrieval():
    """测试检索功能"""
    log("\n" + "=" * 60)
    log("测试 2: 检索功能")
    log("=" * 60)

    try:
        # 测试查询
        test_queries = [
            "雇主责任险的保障范围是什么？",
            "团体意外险包括哪些内容？",
            "装修保险的理赔流程"
        ]

        for query in test_queries:
            log(f"\n查询: {query}")
            log("-" * 40)

            # 执行检索
            docs = retrieve_documents(query, top_k=3)

            if docs:
                log(f"✅ 检索成功，找到 {len(docs)} 个相关文档")
                log(f"\n{format_retrieved_docs(docs)}")
            else:
                log("⚠️  未找到相关文档")

        return True

    except Exception as e:
        log(f"❌ 检索测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_elasticsearch_connection():
    """测试 Elasticsearch 连接"""
    log("\n" + "=" * 60)
    log("测试 3: Elasticsearch 连接")
    log("=" * 60)

    try:
        from rag.elasticsearch_store import get_elasticsearch_store

        es_store = get_elasticsearch_store()

        # 测试连接
        info = es_store.client.info()
        log(f"✅ Elasticsearch 连接成功")
        log(f"集群名称: {info['cluster_name']}")
        log(f"Elasticsearch 版本: {info['version']['number']}")

        # 检查索引
        if es_store.index_exists():
            stats = es_store.get_index_stats()
            log(f"✅ 索引存在: {stats['index_name']}")
            log(f"文档总数: {stats['total_docs']}")
        else:
            log("⚠️  索引不存在，请先运行初始化: python scripts/init_index.py")

        return True

    except Exception as e:
        log(f"❌ Elasticsearch 连接失败: {e}")
        log("\n请检查:")
        log("  1. Elasticsearch 是否启动")
        log("  2. .env 文件中的 ES 配置是否正确")
        log("  3. 用户名和密码是否正确")
        return False


def test_document_loading():
    """测试文档加载"""
    log("\n" + "=" * 60)
    log("测试 4: 文档加载")
    log("=" * 60)

    try:
        from rag.chunking import load_and_chunk_documents, get_document_stats

        settings = get_settings()
        log(f"文档目录: {settings.docs_dir}")

        documents = load_and_chunk_documents()

        if documents:
            stats = get_document_stats(documents)
            log(f"✅ 文档加载成功")
            log(f"  总文档数: {stats['total_documents']}")
            log(f"  总字符数: {stats['total_characters']:,}")
            log(f"  文件数: {stats['files_processed']}")
            return True
        else:
            log("❌ 没有加载到文档")
            return False

    except Exception as e:
        log(f"❌ 文档加载失败: {e}")
        return False


def main():
    """主测试函数"""
    logger = setup_logging()

    log("=" * 60)
    log("RAG 检索系统功能测试")
    log("=" * 60)

    results = []

    # 运行测试
    results.append(("Elasticsearch 连接", test_elasticsearch_connection()))
    results.append(("Embedding 功能", test_embedding()))
    results.append(("文档加载", test_document_loading()))
    results.append(("检索功能", test_retrieval()))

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
        log("\n🎉 所有测试通过！RAG 检索系统运行正常。")
        log("\n下一步:")
        log("  可以开始阶段 2: Prompt 模板设计")
    else:
        log("\n⚠️  部分测试失败，请检查上述错误信息")

    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
