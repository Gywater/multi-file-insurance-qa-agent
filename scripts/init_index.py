r"""
初始化索引脚本

首次运行时，用于：
1. 创建 Elasticsearch 索引
2. 加载文档
3. 分块处理
4. 向量化
5. 存储到 Elasticsearch
6. 更新 manifest

使用方法:
    python scripts/init_index.py
    或
    venv\\Scripts\\python.exe scripts/init_index.py
"""
import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.settings import get_settings
from config.constants import ErrorMessage
from rag.embeddings import get_embedding_service
from rag.chunking import load_and_chunk_documents, get_document_stats
from rag.elasticsearch_store import get_elasticsearch_store
from rag.manifest import get_manifest_manager
from utils.logger import setup_logging, log


def initialize_index(force_rebuild: bool = False) -> bool:
    """
    初始化 Elasticsearch 索引

    Args:
        force_rebuild: 是否强制重建索引（如果已存在）

    Returns:
        bool: 是否成功
    """
    logger = setup_logging()
    log("=" * 60)
    log("开始初始化 RAG 检索索引")
    log("=" * 60)

    try:
        settings = get_settings()
        manifest_manager = get_manifest_manager()
        es_store = get_elasticsearch_store()

        # ========================================
        # 步骤 1: 检查并创建 Elasticsearch 索引
        # ========================================
        log("\n[步骤 1/6] 创建 Elasticsearch 索引")

        if es_store.index_exists():
            if force_rebuild:
                log(f"索引已存在，强制重建: {es_store.index_name}")
                es_store.delete_index()
            else:
                log(f"索引已存在: {es_store.index_name}")
                log("跳过索引创建，直接进行文档处理")
        else:
            es_store.create_index()

        # ========================================
        # 步骤 2: 加载文档
        # ========================================
        log("\n[步骤 2/6] 加载文档")
        log(f"文档目录: {settings.docs_dir}")

        try:
            documents = load_and_chunk_documents()
        except ValueError as e:
            log(f"错误: {e}")
            log("请确保 docs/ 目录中存在支持的文档文件（.txt, .pdf）")
            return False

        if not documents:
            log("错误: 没有加载到任何文档")
            return False

        # 显示文档统计
        stats = get_document_stats(documents)
        log(f"文档总数: {stats['total_documents']}")
        log(f"总字符数: {stats['total_characters']:,}")
        log(f"文件数: {stats['files_processed']}")

        # ========================================
        # 步骤 3: 获取 embeddings
        # ========================================
        log("\n[步骤 3/6] 向量化文档")
        log(f"Embedding 模型: {settings.embedding_model}")
        log(f"向量维度: {settings.embedding_dims}")
        log("正在向量化文档...")

        embedding_service = get_embedding_service()

        # 为每个文档块生成 embedding
        documents_to_index = []
        for i, doc in enumerate(documents):
            if (i + 1) % 10 == 0:
                log(f"处理进度: {i + 1}/{len(documents)}")

            # 获取 embedding
            embedding = embedding_service.embed_query(doc.text)

            # 准备 ES 文档
            doc_id = f"{doc.metadata.get('file_name', 'unknown')}_{doc.metadata.get('chunk_index', 0)}"
            documents_to_index.append({
                "id": doc_id,
                "text": doc.text,
                "embedding": embedding,
                "metadata": doc.metadata
            })

        log(f"向量化完成: {len(documents_to_index)} 个文档块")

        # ========================================
        # 步骤 4: 存储到 Elasticsearch
        # ========================================
        log("\n[步骤 4/6] 存储到 Elasticsearch")

        success_count = es_store.add_documents(documents_to_index)

        if success_count == 0:
            log("错误: 没有文档被成功添加到 Elasticsearch")
            return False

        log(f"成功添加 {success_count} 个文档到 Elasticsearch")

        # ========================================
        # 步骤 5: 更新 manifest
        # ========================================
        log("\n[步骤 5/6] 更新 manifest")

        # 按文件统计块数
        from collections import defaultdict
        file_chunks = defaultdict(int)
        for doc in documents:
            file_name = doc.metadata.get("file_name", "unknown")
            file_chunks[file_name] += 1

        # 更新或创建文件记录
        for file_name, chunk_count in file_chunks.items():
            manifest_manager.update_file_record(file_name, chunk_count)
            log(f"  记录文件: {file_name} ({chunk_count} 个块)")

        manifest_manager.save_manifest()
        log("Manifest 已更新")

        # ========================================
        # 步骤 6: 验证
        # ========================================
        log("\n[步骤 6/6] 验证索引")

        index_stats = es_store.get_index_stats()
        log(f"索引名称: {index_stats['index_name']}")
        log(f"文档总数: {index_stats['total_docs']}")

        if index_stats.get("error"):
            log("警告: 无法获取索引统计信息")
        else:
            log("✅ 索引验证成功")

        # ========================================
        # 完成
        # ========================================
        log("\n" + "=" * 60)
        log("初始化完成！")
        log("=" * 60)
        log("\n下一步:")
        log("  可以开始使用 RAG 检索功能")
        log("  运行测试: python scripts/test_rag.py")

        return True

    except Exception as e:
        log(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        return False


def update_incremental():
    """
    增量更新索引

    检测文档变更，只处理新增和修改的文件
    """
    logger = setup_logging()
    log("=" * 60)
    log("增量更新索引")
    log("=" * 60)

    try:
        manifest_manager = get_manifest_manager()
        embedding_service = get_embedding_service()
        es_store = get_elasticsearch_store()

        # 检测变更
        log("\n[检测变更] 扫描文档目录...")
        new_files, modified_files, deleted_files = manifest_manager.detect_changes()

        # 处理删除的文件
        if deleted_files:
            log(f"\n[删除文档] 处理 {len(deleted_files)} 个删除的文件")
            for file_name in deleted_files:
                es_store.delete_by_source(file_name)
                manifest_manager.remove_file_record(file_name)
                log(f"  已删除: {file_name}")

        # 处理新增和修改的文件
        from rag.chunking import load_documents_from_directory, chunk_documents

        files_to_process = new_files + modified_files

        if not files_to_process:
            log("\n[完成] 没有文件变更需要处理")
            return True

        log(f"\n[处理文件] 需要处理 {len(files_to_process)} 个文件")

        for file_name in files_to_process:
            log(f"\n[处理文件] {file_name}")

            # 加载单个文件
            file_path = os.path.join(get_manifest_manager().settings.docs_dir, file_name)
            from llama_index.core import SimpleDirectoryReader

            # 创建临时目录，只包含这一个文件
            import tempfile
            import shutil

            temp_dir = tempfile.mkdtemp()
            temp_file = os.path.join(temp_dir, file_name)
            shutil.copy(file_path, temp_file)

            try:
                # 加载文档
                reader = SimpleDirectoryReader(temp_dir)
                documents = reader.load_data()

                if not documents:
                    log(f"  跳过: 无法加载文档")
                    continue

                # 分块
                chunks = chunk_documents(documents)

                if not chunks:
                    log(f"  跳过: 无法分块")
                    continue

                # 向量化
                log(f"  向量化: {len(chunks)} 个块")
                documents_to_index = []
                for doc in chunks:
                    embedding = embedding_service.embed_query(doc.text)
                    doc_id = f"{file_name}_{doc.metadata.get('chunk_index', 0)}"
                    documents_to_index.append({
                        "id": doc_id,
                        "text": doc.text,
                        "embedding": embedding,
                        "metadata": doc.metadata
                    })

                # 存储到 ES（先删除旧的）
                es_store.delete_by_source(file_name)
                es_store.add_documents(documents_to_index)

                # 更新 manifest
                manifest_manager.update_file_record(file_name, len(chunks))
                log(f"  完成: 处理了 {len(chunks)} 个块")

            finally:
                # 清理临时目录
                shutil.rmtree(temp_dir, ignore_errors=True)

        # 保存 manifest
        manifest_manager.save_manifest()
        log("\n[完成] Manifest 已更新")

        return True

    except Exception as e:
        log(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="初始化或更新 RAG 索引")
    parser.add_argument(
        "--force",
        action="store_true",
        help="强制重建索引（删除现有索引）"
    )
    parser.add_argument(
        "--incremental",
        action="store_true",
        help="增量更新索引（只处理变更的文件）"
    )

    args = parser.parse_args()

    if args.incremental:
        # 增量更新模式
        success = update_incremental()
    else:
        # 完整初始化模式
        success = initialize_index(force_rebuild=args.force)

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
