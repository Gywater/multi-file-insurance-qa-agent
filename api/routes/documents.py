"""
文档管理API路由
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from rag.elasticsearch_store import get_elasticsearch_store
from rag.manifest import load_manifest, save_manifest
from rag.chunking import process_document

router = APIRouter()

class ReloadRequest(BaseModel):
    force: bool = False

class ReloadResponse(BaseModel):
    status: str
    files_processed: int
    errors: List[str]

@router.post("/reload", response_model=ReloadResponse)
async def reload_documents(request: ReloadRequest):
    """重新加载文档并更新索引"""
    try:
        es_store = get_elasticsearch_store()

        # 读取manifest
        manifest = load_manifest()

        # 扫描docs目录
        import os
        docs_dir = "docs"
        files = [f for f in os.listdir(docs_dir) if f.endswith(('.txt', '.pdf'))]

        files_processed = 0
        errors = []

        for file_name in files:
            try:
                file_path = os.path.join(docs_dir, file_name)

                # 计算文件哈希
                import hashlib
                with open(file_path, 'rb') as f:
                    file_hash = hashlib.sha256(f.read()).hexdigest()

                # 检查是否需要更新
                if not request.force:
                    if file_name in manifest.get("files", {}):
                        if manifest["files"][file_name]["hash"] == file_hash:
                            continue  # 文件未改变，跳过

                # 处理文档
                documents = process_document(file_path)
                es_store.delete_by_source(file_name)  # 删除旧文档
                es_store.add_documents(documents)  # 添加新文档

                # 更新manifest
                if "files" not in manifest:
                    manifest["files"] = {}
                manifest["files"][file_name] = {
                    "hash": file_hash,
                    "last_updated": datetime.now().isoformat(),
                    "chunks": len(documents)
                }

                files_processed += 1

            except Exception as e:
                errors.append(f"{file_name}: {str(e)}")

        # 保存manifest
        save_manifest(manifest)

        return ReloadResponse(
            status="success",
            files_processed=files_processed,
            errors=errors
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class StatusResponse(BaseModel):
    total_docs: int
    last_updated: str
    files: List[dict]

@router.get("/status", response_model=StatusResponse)
async def get_documents_status():
    """获取文档索引状态"""
    try:
        manifest = load_manifest()
        es_store = get_elasticsearch_store()
        stats = es_store.get_index_stats()

        return StatusResponse(
            total_docs=stats.get("total_docs", 0),
            last_updated=manifest.get("metadata", {}).get("last_indexed") or "",
            files=[
                {"name": name, **info}
                for name, info in manifest.get("files", {}).items()
            ]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
