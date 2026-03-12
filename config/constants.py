"""
常量定义模块
定义应用中使用的各种常量
"""

# ========================================
# 应用信息
# ========================================
APP_NAME = "保险智能问答助手"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "基于 LlamaIndex + LangChain + LangGraph 的多文件智能问答系统"

# ========================================
# 查询类型
# ========================================
class QueryType:
    """查询类型常量"""
    EMERGENCY = "emergency"          # 紧急查询
    INFORMATIONAL = "informational"  # 信息查询
    ANALYTICAL = "analytical"        # 分析查询


# ========================================
# 处理模式
# ========================================
class ProcessingMode:
    """处理模式常量"""
    REACTIVE = "reactive"            # 反应式处理
    DELIBERATIVE = "deliberative"    # 深思熟虑处理


# ========================================
# 消息角色
# ========================================
class MessageRole:
    """消息角色常量"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


# ========================================
# 文档状态
# ========================================
class DocumentStatus:
    """文档状态常量"""
    NEW = "new"                      # 新增
    MODIFIED = "modified"            # 修改
    DELETED = "deleted"              # 删除
    INDEXED = "indexed"              # 已索引
    ERROR = "error"                  # 错误


# ========================================
# Elasticsearch 配置
# ========================================
ES_INDEX_NAME = "insurance_docs"     # ES 索引名称
ES_CHUNK_SIZE = 1000                # 分块大小
ES_CHUNK_OVERLAP = 200              # 分块重叠
ES_VECTOR_DIMS = 1024               # 向量维度

# ========================================
# 对话记忆配置
# ========================================
SHORT_TERM_TURNS = 5                # 短期对话轮数
MEDIUM_TERM_TURNS = 15              # 中期对话轮数
SUMMARY_INTERVAL = 5                # 汇总间隔（轮）

# ========================================
# WebSocket 消息类型
# ========================================
class WSMessageType:
    """WebSocket 消息类型常量"""
    THINKING = "thinking"            # 思考中
    SEARCHING = "searching"          # 检索中
    ANALYZING = "analyzing"          # 分析中
    RESPONDING = "responding"        # 响应中
    DONE = "done"                    # 完成
    ERROR = "error"                  # 错误


# ========================================
# 文件类型
# ========================================
SUPPORTED_FILE_TYPES = [
    ".txt",
    ".pdf",
    ".md",
]

# ========================================
# 日志格式
# ========================================
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# ========================================
# 错误消息
# ========================================
class ErrorMessage:
    """错误消息常量"""
    # 配置错误
    MISSING_API_KEY = "未设置 DASHSCOPE_API_KEY 环境变量"
    MISSING_ES_CONFIG = "未配置 Elasticsearch 连接信息"

    # 文档错误
    DOC_DIR_NOT_FOUND = "文档目录不存在"
    NO_DOCUMENTS_FOUND = "未找到任何文档"

    # Elasticsearch 错误
    ES_CONNECTION_FAILED = "Elasticsearch 连接失败"
    ES_INDEX_ERROR = "Elasticsearch 索引操作失败"

    # LLM 错误
    LLM_CALL_FAILED = "LLM 调用失败"
    LLM_TIMEOUT = "LLM 调用超时"

    # 检索错误
    RETRIEVAL_FAILED = "文档检索失败"
    NO_RELEVANT_DOCS = "未找到相关文档"
