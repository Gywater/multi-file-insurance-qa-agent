"""
Elasticsearch 向量存储模块

处理与 Elasticsearch 的交互，包括：
- 连接管理（HTTPS + 证书处理）
- 索引创建和配置
- 文档的增删改查
- 向量相似度检索
"""
import json
from typing import List, Dict, Any, Optional
from pathlib import Path

try:
    from elasticsearch import Elasticsearch
    from elasticsearch.exceptions import NotFoundError, RequestError
except ImportError as e:
    raise ImportError(
        f"无法导入 Elasticsearch 模块: {e}\n"
        "请确保已安装: pip install elasticsearch>=8.0.0"
    )

from config.settings import get_settings
from config.constants import ES_INDEX_NAME
from utils.ssl_helper import get_http_client


class ElasticsearchStore:
    """
    Elasticsearch 向量存储类

    管理与 Elasticsearch 的交互，包括索引创建、文档增删改查等
    """

    def __init__(self, index_name: str = None):
        """
        初始化 Elasticsearch 存储

        Args:
            index_name: 索引名称（默认使用 ES_INDEX_NAME）
        """
        self.settings = get_settings()
        self.index_name = index_name or ES_INDEX_NAME
        self._client: Optional[Elasticsearch] = None

    @property
    def client(self) -> Elasticsearch:
        """
        获取 Elasticsearch 客户端（懒加载）

        Returns:
            Elasticsearch: ES 客户端实例
        """
        if self._client is None:
            self._client = self._create_client()
        return self._client

    def _create_client(self) -> Elasticsearch:
        """
        创建 Elasticsearch 客户端

        Returns:
            Elasticsearch: 配置好的客户端实例
        """
        return Elasticsearch(
            [self.settings.elasticsearch_host],
            basic_auth=(
                self.settings.elasticsearch_username,
                self.settings.elasticsearch_password
            ),
            verify_certs=self.settings.elasticsearch_verify_certs,
            ssl_show_warn=False,
            # 连接池配置
            max_retries=3,
            retry_on_timeout=True,
        )

    def create_index(self, force: bool = False) -> bool:
        """
        创建 Elasticsearch 索引

        Args:
            force: 是否强制重建索引（如果已存在）

        Returns:
            bool: 是否创建成功

        Raises:
            RequestError: 创建索引失败时
        """
        # 检查索引是否存在
        if self.client.indices.exists(index=self.index_name):
            if force:
                print(f"[索引删除] 删除已存在的索引: {self.index_name}")
                self.client.indices.delete(index=self.index_name)
            else:
                print(f"[索引存在] 索引已存在: {self.index_name}")
                return False

        # 索引配置
        index_config = {
            "settings": {
                "number_of_shards": 1,
                "number_of_replicas": 0,
                "analysis": {
                    "analyzer": {
                        "ik_max_word": {
                            "type": "custom",
                            "tokenizer": "ik_max_word"
                        },
                        "ik_smart": {
                            "type": "custom",
                            "tokenizer": "ik_smart"
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "text": {
                        "type": "text",
                        "analyzer": "ik_max_word",
                        "search_analyzer": "ik_smart"
                    },
                    "embedding": {
                        "type": "dense_vector",
                        "dims": self.settings.embedding_dims,
                        "index": True,
                        "similarity": "cosine"
                    },
                    "metadata": {
                        "type": "object",
                        "properties": {
                            "file_name": {
                                "type": "keyword"
                            },
                            "chunk_index": {
                                "type": "integer"
                            },
                            "chunk_size": {
                                "type": "integer"
                            }
                        }
                    }
                }
            }
        }

        # 创建索引
        try:
            self.client.indices.create(index=self.index_name, body=index_config)
            print(f"[索引创建] 成功创建索引: {self.index_name}")
            return True
        except RequestError as e:
            print(f"[索引创建] 创建索引失败: {e}")
            raise

    def add_documents(self, documents: List[Dict[str, Any]]) -> int:
        """
        批量添加文档到索引

        Args:
            documents: 文档列表，每个文档包含 text, embedding, metadata

        Returns:
            int: 成功添加的文档数量
        """
        if not documents:
            print("[添加文档] 没有需要添加的文档")
            return 0

        # 批量插入
        actions = []
        for doc in documents:
            action = {
                "_index": self.index_name,
                "_id": doc.get("id"),
                "_source": {
                    "text": doc.get("text"),
                    "embedding": doc.get("embedding"),
                    "metadata": doc.get("metadata", {})
                }
            }
            actions.append(action)

        # 使用 bulk API 批量插入
        from elasticsearch.helpers import bulk

        success, failed = bulk(
            self.client,
            actions,
            raise_on_error=False,
            stats_only=True
        )

        print(f"[添加文档] 成功: {success}, 失败: {failed}")

        return success

    def search(self,
              query_vector: List[float],
              top_k: int = 5,
              min_score: float = 0.7) -> List[Dict[str, Any]]:
        """
        向量相似度检索

        Args:
            query_vector: 查询向量
            top_k: 返回最相似的 K 个结果
            min_score: 最小相似度阈值

        Returns:
            List[Dict]: 检索结果列表
        """
        # KNN 查询配置
        search_body = {
            "knn": {
                "field": "embedding",
                "query_vector": query_vector,
                "k": top_k,
                "num_candidates": 100
            },
            "min_score": min_score,
            "_source": ["text", "metadata"]
        }

        try:
            response = self.client.search(
                index=self.index_name,
                body=search_body
            )

            # 解析结果
            results = []
            for hit in response["hits"]["hits"]:
                results.append({
                    "text": hit["_source"]["text"],
                    "metadata": hit["_source"]["metadata"],
                    "score": hit["_score"]
                })

            return results

        except RequestError as e:
            print(f"[向量检索] 检索失败: {e}")
            return []

    def delete_by_source(self, file_name: str) -> int:
        """
        删除指定来源文件的所有文档

        Args:
            file_name: 文件名

        Returns:
            int: 删除的文档数量
        """
        # 查询所有匹配的文档
        query = {
            "query": {
                "term": {
                    "metadata.file_name.keyword": file_name
                }
            }
        }

        try:
            # 先查询获取文档数量
            response = self.client.search(
                index=self.index_name,
                body=query,
                size=0  # 只返回数量
            )
            count = response["hits"]["total"]["value"]

            if count == 0:
                print(f"[删除文档] 没有找到来自 {file_name} 的文档")
                return 0

            # 删除所有匹配的文档
            response = self.client.delete_by_query(
                index=self.index_name,
                body=query
            )

            deleted = response.get("deleted", 0)
            print(f"[删除文档] 删除了 {deleted} 个来自 {file_name} 的文档")

            return deleted

        except RequestError as e:
            print(f"[删除文档] 删除失败: {e}")
            return 0

    def get_index_stats(self) -> Dict[str, Any]:
        """Get index statistics"""
        try:
            stats = self.client.indices.stats(index=self.index_name)
            result = {
                "index_name": self.index_name,
                "total_docs": stats["indices"][self.index_name]["primaries"]["docs"]["count"],
                "total_size": stats["indices"][self.index_name]["primaries"]["store"]["size_in_bytes"]
            }
            return result
        except RequestError:
            result = {
                "index_name": self.index_name,
                "error": "Unable to get statistics"
            }
            return result

    def index_exists(self) -> bool:
        """
        检查索引是否存在

        Returns:
            bool: 索引是否存在
        """
        return self.client.indices.exists(index=self.index_name)

    def delete_index(self) -> bool:
        """
        删除索引

        Returns:
            bool: 是否删除成功
        """
        try:
            self.client.indices.delete(index=self.index_name)
            print(f"[索引删除] 成功删除索引: {self.index_name}")
            return True
        except NotFoundError:
            print(f"[索引删除] 索引不存在: {self.index_name}")
            return False
        except RequestError as e:
            print(f"[索引删除] 删除失败: {e}")
            return False


# 全局存储实例
_elasticsearch_store: Optional[ElasticsearchStore] = None


def get_elasticsearch_store() -> ElasticsearchStore:
    """
    获取全局 Elasticsearch 存储单例

    Returns:
        ElasticsearchStore: 存储实例
    """
    global _elasticsearch_store
    if _elasticsearch_store is None:
        _elasticsearch_store = ElasticsearchStore()
    return _elasticsearch_store


# 便捷函数
def create_index(force: bool = False) -> bool:
    """便捷函数：创建索引"""
    return get_elasticsearch_store().create_index(force=force)


def add_documents(documents: List[Dict[str, Any]]) -> int:
    """便捷函数：添加文档"""
    return get_elasticsearch_store().add_documents(documents)


def search_documents(query_vector: List[float],
                      top_k: int = 5) -> List[Dict[str, Any]]:
    """便捷函数：向量检索"""
    return get_elasticsearch_store().search(query_vector, top_k=top_k)
