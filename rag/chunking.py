"""
文档分块模块

使用 LangChain 的 RecursiveCharacterTextSplitter 进行文档分块
支持 txt 和 pdf 格式
"""
from typing import List, Any
from pathlib import Path

from config.settings import get_settings
from config.constants import SUPPORTED_FILE_TYPES


def load_documents_from_directory(directory: str) -> List[Any]:
    """
    从目录加载所有文档

    Args:
        directory: 文档目录路径

    Returns:
        List[Any]: LlamaIndex Document 列表
    """
    try:
        from llama_index.core import Document
        from llama_index.core.readers import SimpleDirectoryReader
    except ImportError as e:
        raise ImportError(
            f"无法导入 LlamaIndex 模块: {e}\n"
            "请确保已安装: pip install llama-index-core"
        )

    dir_path = Path(directory)

    if not dir_path.exists():
        raise ValueError(f"文档目录不存在: {directory}")

    if not dir_path.is_dir():
        raise ValueError(f"路径不是目录: {directory}")

    # 使用 SimpleDirectoryReader 加载文档
    reader = SimpleDirectoryReader(
        directory,
        recursive=False,
        required_exts=SUPPORTED_FILE_TYPES,
    )

    documents = reader.load_data()

    print(f"[加载文档] 从 {directory} 加载了 {len(documents)} 个文档")

    return documents


def chunk_documents(documents: List[Any],
                    chunk_size: int = None,
                    chunk_overlap: int = None) -> List[Any]:
    """
    将文档分块

    Args:
        documents: LlamaIndex Document 列表
        chunk_size: 块大小（默认从配置读取）
        chunk_overlap: 块重叠大小（默认从配置读取）

    Returns:
        List[Any]: 分块后的 Document 列表
    """
    try:
        from llama_index.core.node_parser import SentenceSplitter
        from langchain_text_splitters import RecursiveCharacterTextSplitter
    except ImportError as e:
        raise ImportError(
            f"无法导入分块模块: {e}\n"
            "请确保已安装: pip install langchain-text-splitters"
        )

    settings = get_settings()

    # 使用配置的值或默认值
    chunk_size = chunk_size or settings.chunk_size
    chunk_overlap = chunk_overlap or settings.chunk_overlap

    print(f"[文档分块] chunk_size={chunk_size}, chunk_overlap={chunk_overlap}")

    # 使用 LangChain 的 RecursiveCharacterTextSplitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", "。", "！", "？", "，", " ", ""]
    )

    # 分块处理
    chunks = []
    for doc in documents:
        text_chunks = text_splitter.split_text(doc.text)

        for i, chunk in enumerate(text_chunks):
            # 创建新的 Document 对象
            from llama_index.core import Document as LlamaDocument

            chunk_doc = LlamaDocument(
                text=chunk,
                metadata={
                    **doc.metadata,
                    "chunk_index": i,
                    "chunk_size": len(chunk),
                }
            )
            chunks.append(chunk_doc)

    print(f"[文档分块] 生成 {len(chunks)} 个文档块")

    return chunks


def load_and_chunk_documents(directory: str = None,
                            chunk_size: int = None,
                            chunk_overlap: int = None) -> List[Any]:
    """
    从目录加载文档并进行分块（一站式函数）

    Args:
        directory: 文档目录路径（默认从配置读取）
        chunk_size: 块大小
        chunk_overlap: 块重叠大小

    Returns:
        List[Any]: 分块后的 Document 列表
    """
    settings = get_settings()
    directory = directory or settings.docs_dir

    print(f"[开始处理] 文档目录: {directory}")

    # 1. 加载文档
    documents = load_documents_from_directory(directory)

    if not documents:
        raise ValueError("未找到任何文档")

    # 2. 分块处理
    chunks = chunk_documents(documents, chunk_size, chunk_overlap)

    return chunks


def get_document_stats(documents: List[Any]) -> dict:
    """
    获取文档统计信息

    Args:
        documents: Document 列表

    Returns:
        dict: 统计信息字典
    """
    total_chars = sum(len(doc.text) for doc in documents)

    # 按来源文件统计
    file_stats = {}
    for doc in documents:
        file_name = doc.metadata.get("file_name", "未知")
        file_stats[file_name] = file_stats.get(file_name, 0) + 1

    return {
        "total_documents": len(documents),
        "total_characters": total_chars,
        "files_processed": len(file_stats),
        "chunks_per_file": file_stats,
    }


class DocumentChunker:
    """
    文档分块器类

    提供文档加载和分块的功能
    """

    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        """
        初始化文档分块器

        Args:
            chunk_size: 块大小
            chunk_overlap: 块重叠大小
        """
        settings = get_settings()
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap

    def load(self, directory: str) -> List[Any]:
        """加载文档"""
        return load_documents_from_directory(directory)

    def chunk(self, documents: List[Any]) -> List[Any]:
        """分块处理"""
        return chunk_documents(
            documents,
            self.chunk_size,
            self.chunk_overlap
        )

    def load_and_chunk(self, directory: str) -> List[Any]:
        """加载并分块"""
        docs = self.load(directory)
        return self.chunk(docs)


# 便捷函数
def create_chunks(directory: str = None) -> List[Any]:
    """
    便捷函数：创建文档块

    Args:
        directory: 文档目录路径

    Returns:
        List[Any]: 分块后的文档
    """
    return load_and_chunk_documents(directory)


# 适配函数（用于FastAPI后端）
def process_document(file_path: str) -> List[Any]:
    """
    适配函数：处理单个文档（加载+分块）

    Args:
        file_path: 文档文件路径

    Returns:
        List[Any]: 分块后的文档列表
    """
    try:
        from llama_index.core import Document
        from llama_index.core.readers import SimpleDirectoryReader
    except ImportError as e:
        raise ImportError(
            f"无法导入 LlamaIndex 模块: {e}\n"
            "请确保已安装: pip install llama-index-core"
        )

    path = Path(file_path)

    if not path.exists():
        raise ValueError(f"文件不存在: {file_path}")

    if not path.is_file():
        raise ValueError(f"路径不是文件: {file_path}")

    # 从文件名判断文件类型
    file_ext = path.suffix.lower()
    if file_ext not in SUPPORTED_FILE_TYPES:
        raise ValueError(f"不支持的文件类型: {file_ext}")

    # 使用SimpleDirectoryReader加载单个文件
    reader = SimpleDirectoryReader(
        input_files=[file_path],
        recursive=False,
    )

    documents = reader.load_data()
    print(f"[加载文档] 从 {file_path} 加载了 {len(documents)} 个文档")

    # 分块处理
    chunks = chunk_documents(documents)

    return chunks
