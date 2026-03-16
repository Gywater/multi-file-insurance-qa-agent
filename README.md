# 多文件智能问答保险助手 v3.0

基于 **LlamaIndex + LangChain + LangGraph + FastAPI + Streamlit** 的多文件智能问答保险助手系统。

## 架构说明

### 技术栈

- **工作流层**: LangGraph - 三层Agent架构（协调层、数据收集、深度分析、建议生成）
- **检索层**: LlamaIndex + Elasticsearch - 语义检索
- **组件层**: LangChain - LLM、Prompt、工具
- **后端**: FastAPI - REST + WebSocket
- **前端**: Streamlit - Web界面
- **工具模块**: 报告生成、邮件发送

### 项目结构

```
Multi-file Intelligent Question Answering_Agent/
├── agents/                 # Agent模块（LangGraph）
│   ├── nodes/             # 节点实现
│   │   ├── coordinator.py # 协调层节点
│   │   ├── collect_data.py # 数据收集节点
│   │   ├── analyze.py     # 深度分析节点
│   │   └── recommend.py   # 建议生成节点（异步报告生成）
│   ├── state.py           # 状态定义
│   ├── graph.py           # 工作流构建
│   └── langchain_integration.py # LangChain集成
├── rag/                   # RAG检索模块
│   ├── llamaindex_retriever.py  # LlamaIndex检索器
│   ├── llamaindex_store.py      # LlamaIndex存储
│   └── elasticsearch_store.py   # Elasticsearch存储
├── memory/                # 记忆模块
│   └── conversation_memory.py   # 对话记忆
├── api/                   # FastAPI后端
│   ├── routes/           # API路由
│   │   ├── chat.py       # 聊天路由
│   │   └── documents.py  # 文档路由
│   ├── schemas.py        # 数据模型
│   └── main.py           # 主应用
├── frontend/             # 前端API客户端
│   ├── api_client.py     # FastAPI客户端
│   └── components/       # 前端组件
├── ui/                   # Streamlit前端
│   ├── chat.py          # 聊天界面
│   ├── sidebar.py       # 侧边栏
│   └── session.py       # 会话管理
├── tools/               # 工具模块
│   ├── report_tool.py   # 报告生成工具
│   └── email_tool.py    # 邮件发送工具
├── config/              # 配置模块
│   └── settings.py      # 配置设置
├── tests/               # 测试模块
│   ├── test_integration/  # 集成测试
│   ├── test_performance/ # 性能测试
│   └── test_unit/        # 单元测试
├── storage/             # 数据存储
│   ├── elasticsearch/    # ES索引
│   ├── reports/         # 生成的报告
│   └── documents/       # 源文档
├── app.py              # Streamlit前端入口
├── requirements.txt     # Python依赖
└── .env                # 环境变量配置
```

### 核心功能

1. **LangGraph工作流**: 图形化工作流，状态管理更清晰
   - 三层Agent架构（协调层、数据收集、深度分析）
   - 条件路由和循环支持
   - 异步报告生成优化

2. **LlamaIndex检索**: 更强大的语义检索能力
   - 混合检索（语义+关键词）
   - 自动重排序
   - Elasticsearch存储

3. **FastAPI后端**: REST + WebSocket接口
   - 自动生成API文档
   - 流式响应支持
   - 请求验证和错误处理

4. **Streamlit前端**: 现代化Web界面
   - API状态监控
   - 文档管理
   - 会话管理

5. **报告生成**: 自动生成分析报告
   - 异步生成（不阻塞响应）
   - Markdown格式
   - 支持邮件发送

## 启动方式

### 前置条件

1. **安装依赖**
```bash
pip install -r requirements.txt
```

2. **配置环境变量**
```bash
# 复制示例配置
cp .env.example .env

# 编辑.env文件，配置以下内容：
# - DASHSCOPE_API_KEY=your_qwen_api_key
# - MAIL_QQ_USERNAME=your_email@qq.com
# - MAIL_QQ_PASSWORD=your_auth_code
```

3. **启动Elasticsearch**
```bash
# Windows
elasticsearch.bat

# Linux/Mac
./bin/elasticsearch
```

### 启动服务

**方案1: 开发模式（前后端分离）**

```bash
# 终端1: 启动FastAPI后端
cd "F:\AI project\Multi-file Intelligent Question Answering_Agent"
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# 终端2: 启动Streamlit前端
streamlit run app.py
```

**方案2: 快速启动脚本（Windows推荐）** ⚡

双击运行以下脚本即可快速启动：

| 脚本文件 | 功能 | 说明 |
|---------|------|------|
| `start.bat` | 一键启动所有服务 | 自动打开后端和前端窗口 |
| `start_backend.bat` | 仅启动后端 | 适合单独调试后端 |
| `start_frontend.bat` | 仅启动前端 | 适合单独调试前端 |
| `stop.bat` | 停止所有服务 | 一键关闭所有窗口 |

**使用方法**：
```bash
# 在文件资源管理器中双击 start.bat
# 或在命令行中运行：
start.bat
```

**注意**：
- 脚本会自动激活虚拟环境
- 脚本会自动设置 NO_PROXY 环境变量
- 关闭窗口即可停止对应服务

### 访问地址

- **Streamlit前端**: http://localhost:8501
- **FastAPI文档**: http://localhost:8000/docs
- **Elasticsearch**: http://localhost:9200

## 使用方式

### 1. Web界面（推荐）

访问 http://localhost:8501，在聊天界面输入问题。

### 2. REST API

```bash
# 反应式查询
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "什么是雇主责任险？",
    "session_id": "test_001"
  }'

# 深度分析查询
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "请详细分析雇主责任险和团体意外险的区别",
    "session_id": "test_002"
  }'
```

### 3. WebSocket API（流式）

```python
import websockets
import json
import asyncio

async def chat_stream():
    uri = "ws://localhost:8000/api/chat/stream"
    async with websockets.connect(uri) as ws:
        # 发送查询
        await ws.send_json({
            "query": "什么是雇主责任险？",
            "session_id": "test_001"
        })

        # 接收流式响应
        async for message in ws:
            data = json.loads(message)
            print(data["content"], end="")

# 运行
asyncio.run(chat_stream())
```

### 4. Python客户端

```python
from frontend.api_client import get_api_client

api_client = get_api_client()

# 发送查询
response = api_client.chat(
    "什么是雇主责任险？",
    "session_001"
)

print(response["response"])
print(f"处理模式: {response['processing_mode']}")
print(f"文档来源: {response['doc_sources']}")

# 获取文档状态
doc_status = api_client.get_documents_status()
print(f"文档总数: {doc_status['total_docs']}")

# 重新加载文档
result = api_client.reload_documents(force=False)
print(f"处理了 {result['files_processed']} 个文件")
```

## 性能指标

| 场景 | 优化前 | 优化后 | 指标 | 状态 |
|------|--------|--------|------|------|
| 反应式查询 | 9.54秒 | ~10秒 | <15秒 | ✅ |
| 深度分析查询（响应）| 167秒 | ~105秒 | <120秒 | ✅ |
| 深度分析查询（报告）| 同步 | 异步 | 后台生成 | ✅ |
| 文档检索 | ~3秒 | ~3秒 | <5秒 | ✅ |
| API响应时间 | - | <1秒 | <5秒 | ✅ |

**优化说明**:
- 异步报告生成将用户响应时间改善37%
- 用户无需等待报告生成完成
- 报告在后台异步生成

## 测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行集成测试
pytest tests/test_integration/ -v

# 运行性能测试
pytest tests/test_performance/ -v

# 查看测试覆盖率
pytest tests/ --cov=. --cov-report=html
```

## 故障排查

### 常见问题

**1. FastAPI启动失败**
```bash
# 检查端口是否被占用
netstat -ano | findstr :8000

# 更改端口
python -m uvicorn api.main:app --port 8001
```

**2. Elasticsearch连接失败**
```bash
# 检查Elasticsearch是否运行
curl http://localhost:9200

# 查看Elasticsearch日志
# Windows: elasticsearch.log
# Linux: /var/log/elasticsearch/
```

**3. API调用超时**
- 检查网络连接
- 查看FastAPI日志
- 增加超时时间

**4. 前端无法连接后端**
- 确认FastAPI运行在 http://localhost:8000
- 检查配置文件中的 app_host 和 app_port
- 查看浏览器控制台错误

## 开发指南

### 添加新节点

1. 在 `agents/nodes/` 创建新节点文件
2. 实现 `xxx_node(state)` 函数
3. 在 `agents/graph.py` 中注册节点

### 添加新工具

1. 在 `tools/` 创建工具文件
2. 使用 `@tool` 装饰器
3. 在 `tools/__init__.py` 中导出

### 更新前端

1. 更新 `ui/chat.py` 或 `ui/sidebar.py`
2. 使用 `get_api_client()` 调用后端API
3. 更新 `frontend/api_client.py` 如果需要新接口

## 贡献

欢迎提交Issue和Pull Request！

## 许可证

MIT License

## 更新日志

### v3.0 (2026-03-12)

**新增功能**:
- ✅ 异步报告生成优化
- ✅ FastAPI后端集成
- ✅ WebSocket流式接口
- ✅ 完整的集成测试
- ✅ 性能优化

**性能改善**:
- 用户响应时间: 167秒 → 105秒 (↓37%)
- 异步报告生成: 不阻塞用户响应

**文档**:
- 完整的部署文档: `guides/DEPLOYMENT.md`
- API使用示例: `guides/API_EXAMPLES.md`
- 故障排查指南: `guides/TROUBLESHOOTING.md`
- 性能基准报告: `guides/PERFORMANCE_BENCHMARK.md`

### v2.0

- LangGraph工作流
- LlamaIndex检索
- 混合型Agent架构

### v1.0

- 基础RAG问答
- Streamlit界面
