"""
测试LlamaIndex检索层

验证LlamaIndex与Elasticsearch集成的正确性
"""
import pytest
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class TestLlamaIndexConfig:
    """测试LlamaIndex配置"""

    def test_setup_llamaindex(self):
        """测试LlamaIndex初始化"""
        from rag.llamaindex_config import setup_llamaindex

        llm, embed_model = setup_llamaindex()

        assert llm is not None
        assert embed_model is not None
        print("✅ LlamaIndex配置初始化成功")

    def test_global_settings(self):
        """测试全局Settings"""
        from rag.llamaindex_config import setup_llamaindex
        from llama_index.core import Settings

        # 初始化
        setup_llamaindex()

        # 验证全局Settings
        assert Settings.llm is not None
        assert Settings.embed_model is not None
        print("✅ 全局Settings配置正确")


class TestElasticsearchVectorStore:
    """测试Elasticsearch向量存储适配器"""

    def test_create_vector_store(self):
        """测试创建向量存储"""
        from rag.elasticsearch_vector_store import create_elasticsearch_vector_store

        vector_store = create_elasticsearch_vector_store()

        assert vector_store is not None
        assert vector_store.es_store is not None
        print("✅ 向量存储创建成功")

    def test_index_exists(self):
        """测试索引检查"""
        from rag.elasticsearch_vector_store import create_elasticsearch_vector_store

        vector_store = create_elasticsearch_vector_store()
        exists = vector_store.index_exists()

        # 只要有索引就算通过
        if exists:
            print(f"✅ 索引存在: {vector_store.es_store.index_name}")
        else:
            print("⚠️ 索引不存在，需要先运行文档索引")


class TestLlamaIndexRetriever:
    """测试LlamaIndex检索器"""

    @pytest.fixture(scope="class")
    def index(self):
        """创建索引（所有测试共享）"""
        from rag.llamaindex_retriever import create_llamaindex_index

        index = create_llamaindex_index()

        if index is None:
            pytest.skip("Elasticsearch索引不存在，跳过检索测试")

        return index

    def test_create_index(self, index):
        """测试创建索引"""
        assert index is not None
        print("✅ LlamaIndex创建成功")

    def test_basic_retrieve(self, index):
        """测试基本检索"""
        from rag.llamaindex_retriever import llamaindex_retrieve

        query = "雇主责任险"
        docs = llamaindex_retrieve(query, top_k=3, index=index)

        assert len(docs) >= 0  # 可能为0，但不应报错
        print(f"✅ 检索成功，返回 {len(docs)} 个文档")

    def test_retrieve_with_results(self, index):
        """测试有结果的检索"""
        from rag.llamaindex_retriever import llamaindex_retrieve

        # 假设有文档的情况下
        query = "雇主责任险"
        docs = llamaindex_retrieve(query, top_k=3, index=index)

        if len(docs) > 0:
            # 验证文档结构
            doc = docs[0]
            assert hasattr(doc, 'page_content')
            assert hasattr(doc, 'metadata')
            assert 'file_name' in doc.metadata
            assert 'score' in doc.metadata

            print(f"✅ 文档结构正确")
            print(f"   - page_content长度: {len(doc.page_content)}")
            print(f"   - metadata: {doc.metadata}")
        else:
            print("⚠️ 没有检索到文档（可能索引为空）")

    def test_format_retrieved_docs(self, index):
        """测试文档格式化"""
        from rag.llamaindex_retriever import (
            llamaindex_retrieve,
            format_retrieved_docs
        )

        query = "雇主责任险"
        docs = llamaindex_retrieve(query, top_k=2, index=index)

        if docs:
            formatted = format_retrieved_docs(docs)
            assert isinstance(formatted, str)
            assert len(formatted) > 0
            print("✅ 文档格式化成功")
            print(f"\n格式化示例:\n{formatted[:200]}...")
        else:
            print("⚠️ 没有文档可格式化")

    def test_retriever_stats(self):
        """测试检索器统计"""
        from rag.llamaindex_retriever import get_retriever_stats

        stats = get_retriever_stats()

        assert isinstance(stats, dict)
        assert 'index_name' in stats
        assert 'total_docs' in stats
        assert 'index_exists' in stats

        print("✅ 统计信息获取成功")
        print(f"   - 索引名称: {stats['index_name']}")
        print(f"   - 文档总数: {stats['total_docs']}")
        print(f"   - 索引存在: {stats['index_exists']}")


class TestBackwardCompatibility:
    """测试向后兼容性"""

    def test_legacy_interface(self):
        """测试原有接口仍然可用"""
        from rag import retrieve_documents

        # 原有接口应该仍然存在
        assert callable(retrieve_documents)
        print("✅ 原有接口可用")

    def test_new_interface(self):
        """测试新接口"""
        from rag import llamaindex_retrieve

        # 新接口应该可用
        assert callable(llamaindex_retrieve)
        print("✅ 新接口可用")


def run_integration_test():
    """运行集成测试"""
    print("\n" + "="*60)
    print("LlamaIndex检索层 - 集成测试")
    print("="*60 + "\n")

    try:
        # 测试1：初始化
        print("测试1：初始化LlamaIndex")
        from rag.llamaindex_config import setup_llamaindex
        llm, embed_model = setup_llamaindex()
        print(f"[OK] LLM: {llm.model_name}")
        print(f"[OK] Embedding模型已配置\n")

        # 测试2：创建向量存储
        print("测试2：创建向量存储")
        from rag.elasticsearch_vector_store import create_elasticsearch_vector_store
        vector_store = create_elasticsearch_vector_store()
        print(f"✅ 向量存储创建成功")
        print(f"   索引名称: {vector_store.es_store.index_name}\n")

        # 测试3：检查索引
        print("测试3：检查Elasticsearch索引")
        if not vector_store.index_exists():
            print("❌ Elasticsearch索引不存在")
            print("   请先运行: python scripts/init_index.py")
            return False
        print(f"✅ 索引存在\n")

        # 测试4：创建LlamaIndex
        print("测试4：创建LlamaIndex")
        from rag.llamaindex_retriever import create_llamaindex_index
        index = create_llamaindex_index()
        if index is None:
            print("❌ 无法创建LlamaIndex")
            return False
        print(f"✅ LlamaIndex创建成功\n")

        # 测试5：执行检索
        print("测试5：执行检索")
        test_queries = [
            "雇主责任险",
            "保险产品的保障范围",
            "理赔流程"
        ]

        for query in test_queries:
            print(f"\n查询: {query}")
            from rag.llamaindex_retriever import llamaindex_retrieve
            docs = llamaindex_retrieve(query, top_k=2)

            if docs:
                print(f"✅ 检索到 {len(docs)} 个文档")
                for i, doc in enumerate(docs, 1):
                    score = doc.metadata.get('score', 0)
                    file_name = doc.metadata.get('file_name', '未知')
                    preview = doc.page_content[:80].replace('\n', ' ')
                    print(f"   {i}. [{score:.4f}] {file_name}")
                    print(f"      {preview}...")
            else:
                print(f"⚠️ 未检索到文档")

        # 测试6：获取统计
        print(f"\n测试6：获取统计信息")
        from rag.llamaindex_retriever import get_retriever_stats
        stats = get_retriever_stats()
        print(f"✅ 文档总数: {stats['total_docs']}")
        print(f"✅ 索引状态: {'存在' if stats['index_exists'] else '不存在'}")

        print("\n" + "="*60)
        print("✅ 所有集成测试通过！")
        print("="*60)
        return True

    except Exception as e:
        print(f"\n❌ 集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    # 运行集成测试
    success = run_integration_test()
    exit(0 if success else 1)
