"""
文件哈希追踪模块

实现增量更新功能，通过文件哈希值检测文档变更
支持新增、修改、删除文件的检测
"""
import json
import os
from pathlib import Path
from typing import List, Dict, Any, Tuple
from datetime import datetime

from config.settings import get_settings
from config.constants import DocumentStatus
from utils.helpers import (
    calculate_file_hash,
    get_file_size,
    get_file_modification_time,
    format_timestamp,
    ensure_dir_exists,
    is_supported_file
)


class ManifestManager:
    """
    Manifest 管理类

    管理文件哈希记录，检测文档变更
    """

    def __init__(self):
        """初始化 Manifest 管理器"""
        self.settings = get_settings()
        self.manifest_path = self.settings.manifest_path
        self._manifest: Dict[str, Any] = None

    @property
    def manifest(self) -> Dict[str, Any]:
        """获取 manifest 数据（懒加载）"""
        if self._manifest is None:
            self._manifest = self._load_manifest()
        return self._manifest

    def _load_manifest(self) -> Dict[str, Any]:
        """
        从文件加载 manifest

        Returns:
            Dict: manifest 数据
        """
        if os.path.exists(self.manifest_path):
            try:
                with open(self.manifest_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                print(f"[Manifest] 从 {self.manifest_path} 加载 manifest")
                return data
            except json.JSONDecodeError as e:
                print(f"[Manifest] Manifest 文件损坏，将创建新的: {e}")
                return self._create_empty_manifest()
        else:
            print(f"[Manifest] Manifest 文件不存在，创建新的")
            return self._create_empty_manifest()

    def _create_empty_manifest(self) -> Dict[str, Any]:
        """
        创建空的 manifest

        Returns:
            Dict: 空 manifest 数据
        """
        return {
            "version": "1.0",
            "files": {},
            "metadata": {
                "total_files": 0,
                "total_chunks": 0,
                "last_updated": None,
                "last_indexed": None
            }
        }

    def save_manifest(self) -> None:
        """
        保存 manifest 到文件
        """
        ensure_dir_exists(os.path.dirname(self.manifest_path))

        # 更新时间戳
        self.manifest["metadata"]["last_updated"] = format_timestamp()

        with open(self.manifest_path, 'w', encoding='utf-8') as f:
            json.dump(self.manifest, f, ensure_ascii=False, indent=2)

        print(f"[Manifest] Manifest 已保存到 {self.manifest_path}")

    def detect_changes(self, docs_dir: str = None) -> Tuple[List[str], List[str], List[str]]:
        """
        检测文件变更

        Args:
            docs_dir: 文档目录路径（默认从配置读取）

        Returns:
            Tuple: (新增文件列表, 修改文件列表, 删除文件列表)
        """
        docs_dir = docs_dir or self.settings.docs_dir
        docs_path = Path(docs_dir)

        if not docs_path.exists():
            raise ValueError(f"文档目录不存在: {docs_dir}")

        new_files = []
        modified_files = []
        deleted_files = []

        # 获取当前目录中的所有支持格式的文件
        current_files = set()
        for file_path in docs_path.iterdir():
            if file_path.is_file() and is_supported_file(str(file_path)):
                file_name = file_path.name
                current_files.add(file_name)

                # 计算文件哈希
                file_hash = calculate_file_hash(str(file_path))

                # 检查是否在 manifest 中
                if file_name not in self.manifest["files"]:
                    # 新增文件
                    new_files.append(file_name)
                else:
                    # 检查哈希值是否变化
                    stored_hash = self.manifest["files"][file_name].get("hash")
                    if file_hash != stored_hash:
                        # 文件被修改
                        modified_files.append(file_name)

        # 检查删除的文件
        for file_name in self.manifest["files"]:
            if file_name not in current_files:
                deleted_files.append(file_name)

        print(f"[变更检测] 新增: {len(new_files)}, 修改: {len(modified_files)}, 删除: {len(deleted_files)}")

        return new_files, modified_files, deleted_files

    def update_file_record(self, file_name: str,
                          chunk_count: int = 0,
                          file_path: str = None) -> Dict[str, Any]:
        """
        更新文件记录

        Args:
            file_name: 文件名
            chunk_count: 分块数量
            file_path: 文件完整路径（用于计算哈希）

        Returns:
            Dict: 文件记录
        """
        docs_dir = file_path or self.settings.docs_dir
        full_path = os.path.join(docs_dir, file_name)

        # 计算文件信息
        file_hash = calculate_file_hash(full_path)
        file_size = get_file_size(full_path)
        mod_time = get_file_modification_time(full_path)

        # 更新 manifest
        self.manifest["files"][file_name] = {
            "hash": file_hash,
            "size": file_size,
            "last_modified": mod_time,
            "indexed_at": format_timestamp(),
            "chunks": chunk_count,
            "status": DocumentStatus.INDEXED
        }

        # 更新元数据
        self._update_metadata()

        return self.manifest["files"][file_name]

    def remove_file_record(self, file_name: str) -> bool:
        """
        删除文件记录

        Args:
            file_name: 文件名

        Returns:
            bool: 是否删除成功
        """
        if file_name in self.manifest["files"]:
            del self.manifest["files"][file_name]
            self._update_metadata()
            return True
        return False

    def _update_metadata(self) -> None:
        """更新 manifest 元数据"""
        self.manifest["metadata"]["total_files"] = len(self.manifest["files"])
        self.manifest["metadata"]["total_chunks"] = sum(
            f.get("chunks", 0) for f in self.manifest["files"].values()
        )

    def get_file_record(self, file_name: str) -> Dict[str, Any]:
        """
        获取文件记录

        Args:
            file_name: 文件名

        Returns:
            Dict: 文件记录，如果不存在返回 None
        """
        return self.manifest["files"].get(file_name)

    def get_all_files(self) -> List[str]:
        """
        获取所有已跟踪的文件列表

        Returns:
            List[str]: 文件名列表
        """
        return list(self.manifest["files"].keys())

    def is_indexed(self, file_name: str) -> bool:
        """
        检查文件是否已索引

        Args:
            file_name: 文件名

        Returns:
            bool: 是否已索引
        """
        record = self.get_file_record(file_name)
        return record is not None and record.get("status") == DocumentStatus.INDEXED

    def reset(self) -> None:
        """重置 manifest"""
        self._manifest = self._create_empty_manifest()
        self.save_manifest()
        print("[Manifest] Manifest 已重置")


class FileWatcher:
    """
    文件监听器（可选功能）

    使用 watchdog 库监听文件系统变更
    默认禁用，可通过环境变量启用
    """

    def __init__(self, callback=None):
        """
        初始化文件监听器

        Args:
            callback: 文件变更回调函数
        """
        self.settings = get_settings()
        self.callback = callback
        self._observer = None

    def start(self, docs_dir: str = None):
        """
        启动文件监听

        Args:
            docs_dir: 监听的目录路径

        Note:
            需要安装 watchdog: pip install watchdog
        """
        if not self.settings.enable_file_watcher:
            print("[文件监听] 文件监听功能未启用")
            print("[文件监听] 要启用请设置: ENABLE_FILE_WATCHER=true")
            return

        try:
            from watchdog.observers import Observer
            from watchdog.events import FileSystemEventHandler
        except ImportError:
            print("[文件监听] watchdog 未安装")
            print("[文件监听] 安装: pip install watchdog")
            return

        docs_dir = docs_dir or self.settings.docs_dir

        class FileChangeHandler(FileSystemEventHandler):
            def __init__(self, callback):
                self.callback = callback

            def on_created(self, event):
                if not event.is_directory:
                    file_path = event.src_path
                    file_name = os.path.basename(file_path)
                    if is_supported_file(file_path):
                        print(f"[文件监听] 文件创建: {file_name}")
                        if self.callback:
                            self.callback(file_name, "created")

            def on_modified(self, event):
                if not event.is_directory:
                    file_path = event.src_path
                    file_name = os.path.basename(file_path)
                    if is_supported_file(file_path):
                        print(f"[文件监听] 文件修改: {file_name}")
                        if self.callback:
                            self.callback(file_name, "modified")

            def on_deleted(self, event):
                if not event.is_directory:
                    file_name = os.path.basename(event.src_path)
                    print(f"[文件监听] 文件删除: {file_name}")
                    if self.callback:
                        self.callback(file_name, "deleted")

        # 创建观察者
        event_handler = FileChangeHandler(self.callback)
        self._observer = Observer()
        self._observer.schedule(event_handler, docs_dir, recursive=False)

        # 启动监听
        self._observer.start()
        print(f"[文件监听] 开始监听目录: {docs_dir}")

    def stop(self):
        """停止文件监听"""
        if self._observer:
            self._observer.stop()
            self._observer.join()
            print("[文件监听] 文件监听已停止")

    def is_running(self) -> bool:
        """
        检查监听器是否正在运行

        Returns:
            bool: 是否正在运行
        """
        return self._observer is not None and self._observer.is_alive()


# 全局实例
_manifest_manager: ManifestManager = None


def get_manifest_manager() -> ManifestManager:
    """
    获取全局 Manifest 管理单例

    Returns:
        ManifestManager: Manifest 管理实例
    """
    global _manifest_manager
    if _manifest_manager is None:
        _manifest_manager = ManifestManager()
    return _manifest_manager


# 便捷函数
def detect_document_changes() -> Tuple[List[str], List[str], List[str]]:
    """便捷函数：检测文档变更"""
    return get_manifest_manager().detect_changes()


def update_file_record(file_name: str, chunk_count: int = 0) -> Dict[str, Any]:
    """便捷函数：更新文件记录"""
    return get_manifest_manager().update_file_record(file_name, chunk_count)


def save_manifest() -> None:
    """便捷函数：保存 manifest"""
    get_manifest_manager().save_manifest()


# 适配函数（用于FastAPI后端）
def load_manifest() -> Dict[str, Any]:
    """
    适配函数：加载manifest（返回完整数据）

    Returns:
        Dict: manifest数据
    """
    return get_manifest_manager().manifest
