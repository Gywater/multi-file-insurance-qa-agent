"""
测试LlamaIndex检索层 - 简化版
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("="*60)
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
    print(f"[OK] 向量存储创建成功")
    print(f"   索引名称: {vector_store.es_store.index_name}\n")

    # 测试3：检查索引
    print("测试3：检查Elasticsearch索引")
    if not vector_store.index_exists():
        print("[ERROR] Elasticsearch索引不存在")
        print("   请先运行文档索引")
        sys.exit(1)
    print(f"[OK] 索引存在\n")

    # 测试4：创建LlamaIndex
    print("测试4：创建LlamaIndex")
    from rag.llamaindex_retriever import create_llamaindex_index
    index = create_llamaindex_index()
    if index is None:
        print("[ERROR] 无法创建LlamaIndex")
        sys.exit(1)
    print(f"[OK] LlamaIndex创建成功\n")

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
            print(f"[OK] 检索到 {len(docs)} 个文档")
            for i, doc in enumerate(docs, 1):
                score = doc.metadata.get('score', 0)
                file_name = doc.metadata.get('file_name', '未知')
                preview = doc.page_content[:80].replace('\n', ' ')
                print(f"   {i}. [{score:.4f}] {file_name}")
                print(f"      {preview}...")
        else:
            print(f"[WARNING] 未检索到文档")

    # 测试6：获取统计
    print(f"\n测试6：获取统计信息")
    from rag.llamaindex_retriever import get_retriever_stats
    stats = get_retriever_stats()
    print(f"[OK] 文档总数: {stats['total_docs']}")
    print(f"[OK] 索引状态: {'存在' if stats['index_exists'] else '不存在'}")

    print("\n" + "="*60)
    print("[SUCCESS] 所有集成测试通过！")
    print("="*60)

except Exception as e:
    print(f"\n[ERROR] 集成测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
