# API使用示例

本文档提供详细的API使用示例，包括REST API、WebSocket、多种编程语言的客户端示例。

## 目录

1. [快速开始](#快速开始)
2. [REST API](#rest-api)
3. [WebSocket API](#websocket-api)
4. [Python客户端](#python客户端)
5. [JavaScript/TypeScript客户端](#javascripttypescript客户端)
6. [cURL示例](#curl示例)
7. [错误处理](#错误处理)
8. [最佳实践](#最佳实践)

---

## 快速开始

### 1. 启动服务

```bash
# 启动Elasticsearch
elasticsearch.bat  # Windows
# 或
./bin/elasticsearch  # Linux/Mac

# 启动FastAPI后端
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# 启动Streamlit前端（可选）
streamlit run app.py
```

### 2. 验证服务

```bash
# 检查健康状态
curl http://localhost:8000/health

# 预期响应:
{
  "status": "healthy",
  "backend": "running",
  "elasticsearch": "connected",
  "timestamp": "2026-03-12T10:30:00"
}
```

---

## REST API

### 基础信息

- **Base URL**: `http://localhost:8000`
- **Content-Type**: `application/json`
- **字符编码**: `UTF-8`

### 1. 健康检查

#### 端点
```
GET /health
```

#### 示例请求

```bash
curl -X GET http://localhost:8000/health
```

#### 示例响应

```json
{
  "status": "healthy",
  "backend": "running",
  "elasticsearch": "connected",
  "timestamp": "2026-03-12T10:30:00.123456"
}
```

---

### 2. 聊天接口（非流式）

#### 端点
```
POST /api/chat
```

#### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| query | string | 是 | 用户问题 |
| session_id | string | 否 | 会话ID，用于多轮对话 |
| use_stream | boolean | 否 | 是否使用流式响应（默认false） |

#### 示例请求

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "什么是雇主责任险？",
    "session_id": "user_session_001"
  }'
```

#### 示例响应（Reactive模式）

```json
{
  "response": "雇主责任险是指...（详细答案）",
  "processing_mode": "reactive",
  "query_type": "factual",
  "metadata": {
    "confidence": 0.92,
    "sources": [
      {
        "file_name": "雇主责任险.txt",
        "relevance_score": 0.95
      }
    ],
    "processing_time": 8.5,
    "llm_model": "qwen-plus",
    "timestamp": "2026-03-12T10:30:15"
  }
}
```

#### 示例响应（Deliberative模式）

```json
{
  "response": "根据对比分析...（深度分析答案）",
  "processing_mode": "deliberative",
  "query_type": "analytical",
  "metadata": {
    "confidence": 0.89,
    "sources": [
      {
        "file_name": "雇主责任险.txt",
        "relevance_score": 0.94
      },
      {
        "file_name": "团体意外险.txt",
        "relevance_score": 0.87
      }
    ],
    "processing_time": 105.3,
    "analysis_summary": {
      "key_points": ["保障对象不同", "保障范围不同"],
      "comparison_table": {...}
    },
    "report_generation_async": true,
    "report_generation_status": "pending",
    "report_task_id": "a1b2c3d4",
    "llm_model": "qwen-plus",
    "timestamp": "2026-03-12T10:31:00"
  }
}
```

---

### 3. 文档状态查询

#### 端点
```
GET /api/documents/status
```

#### 示例请求

```bash
curl -X GET http://localhost:8000/api/documents/status
```

#### 示例响应

```json
{
  "total_docs": 25,
  "indexed_docs": 25,
  "last_updated": "2026-03-12T09:00:00",
  "index_name": "insurance_docs",
  "documents": [
    {
      "file_name": "雇主责任险.txt",
      "doc_id": "doc_001",
      "size": 2048,
      "last_modified": "2026-03-10T15:30:00"
    }
  ]
}
```

---

### 4. 重新加载文档

#### 端点
```
POST /api/documents/reload
```

#### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| force | boolean | 否 | 是否强制重新加载（默认false） |

#### 示例请求

```bash
# 普通重新加载
curl -X POST http://localhost:8000/api/documents/reload \
  -H "Content-Type: application/json" \
  -d '{}'

# 强制重新加载
curl -X POST http://localhost:8000/api/documents/reload \
  -H "Content-Type: application/json" \
  -d '{
    "force": true
  }'
```

#### 示例响应

```json
{
  "status": "success",
  "message": "文档重新加载完成",
  "total_docs": 25,
  "reload_time": "2026-03-12T10:35:00"
}
```

---

## WebSocket API

### 连接端点

```
ws://localhost:8000/api/chat/stream
```

### 连接步骤

1. 建立WebSocket连接
2. 发送初始消息（包含query和session_id）
3. 接收流式响应
4. 关闭连接

### 消息格式

#### 客户端发送

```json
{
  "query": "什么是雇主责任险？",
  "session_id": "ws_session_001"
}
```

#### 服务器响应类型

**1. start** - 会话开始
```json
{
  "type": "start",
  "session_id": "ws_session_001",
  "timestamp": "2026-03-12T10:40:00"
}
```

**2. metadata** - 元数据信息
```json
{
  "type": "metadata",
  "processing_mode": "deliberative",
  "query_type": "analytical",
  "confidence": 0.89
}
```

**3. content** - 内容块
```json
{
  "type": "content",
  "content": "根据对比分析，雇主责任险和团体意外险在...",
  "chunk_index": 1,
  "total_chunks": 10
}
```

**4. source** - 来源信息
```json
{
  "type": "source",
  "source": {
    "file_name": "雇主责任险.txt",
    "relevance_score": 0.94
  }
}
```

**5. end** - 会话结束
```json
{
  "type": "end",
  "session_id": "ws_session_001",
  "total_time": 105.3,
  "timestamp": "2026-03-12T10:41:45"
}
```

**6. error** - 错误信息
```json
{
  "type": "error",
  "error": "查询不能为空",
  "code": "INVALID_QUERY"
}
```

---

## Python客户端

### 1. 使用内置API客户端

```python
from frontend.api_client import APIClient

# 初始化客户端
client = APIClient()

# 或使用自定义base_url
client = APIClient(base_url="http://localhost:8000")
```

### 2. 简单查询

```python
from frontend.api_client import get_api_client

# 获取客户端实例（单例）
api_client = get_api_client()

# 发送查询
response = api_client.chat(
    query="什么是雇主责任险？",
    session_id="python_session_001"
)

# 查看响应
print(f"答案: {response['response']}")
print(f"处理模式: {response['processing_mode']}")
print(f"置信度: {response['metadata']['confidence']}")
```

### 3. 多轮对话

```python
from frontend.api_client import get_api_client

api_client = get_api_client()
session_id = "multi_turn_session_001"

# 第一轮
response1 = api_client.chat(
    query="什么是雇主责任险？",
    session_id=session_id
)
print(f"第一轮: {response1['response']}")

# 第二轮（会使用上下文）
response2 = api_client.chat(
    query="它和团体意外险有什么区别？",
    session_id=session_id
)
print(f"第二轮: {response2['response']}")
```

### 4. 流式响应

```python
from frontend.api_client import get_api_client

api_client = get_api_client()

# 流式查询
for chunk in api_client.chat_stream(
    query="请分析雇主责任险的特点",
    session_id="stream_session_001"
):
    if chunk["type"] == "content":
        print(chunk["content"], end="", flush=True)
    elif chunk["type"] == "metadata":
        print(f"\n处理模式: {chunk['processing_mode']}")
    elif chunk["type"] == "source":
        print(f"\n来源: {chunk['source']['file_name']}")
    elif chunk["type"] == "end":
        print(f"\n总耗时: {chunk['total_time']:.2f}秒")
```

### 5. 文档管理

```python
from frontend.api_client import get_api_client

api_client = get_api_client()

# 查询文档状态
status = api_client.get_documents_status()
print(f"总文档数: {status['total_docs']}")
print(f"最后更新: {status['last_updated']}")

# 重新加载文档
result = api_client.reload_documents(force=False)
print(f"重新加载结果: {result['status']}")

# 健康检查
health = api_client.health_check()
print(f"服务状态: {health['status']}")
```

### 6. 错误处理

```python
from frontend.api_client import APIClient
import requests

client = APIClient()

try:
    response = client.chat(
        query="什么是雇主责任险？",
        session_id="error_test_001"
    )
except requests.exceptions.ConnectionError:
    print("无法连接到后端服务")
except requests.exceptions.Timeout:
    print("请求超时")
except requests.exceptions.HTTPError as e:
    print(f"HTTP错误: {e.response.status_code}")
except Exception as e:
    print(f"未知错误: {e}")
```

---

## JavaScript/TypeScript客户端

### 1. REST API（使用fetch）

```javascript
// 简单查询
async function chatQuery(query, sessionId) {
  const response = await fetch('http://localhost:8000/api/chat', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      query: query,
      session_id: sessionId
    })
  });

  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }

  const data = await response.json();
  return data;
}

// 使用示例
chatQuery('什么是雇主责任险？', 'js_session_001')
  .then(data => {
    console.log('答案:', data.response);
    console.log('处理模式:', data.processing_mode);
    console.log('置信度:', data.metadata.confidence);
  })
  .catch(error => {
    console.error('错误:', error);
  });
```

### 2. WebSocket连接

```javascript
// WebSocket连接
function connectWebSocket(query, sessionId) {
  const ws = new WebSocket('ws://localhost:8000/api/chat/stream');

  let fullResponse = '';
  let metadata = null;

  ws.onopen = () => {
    console.log('WebSocket连接已建立');
    // 发送查询
    ws.send(JSON.stringify({
      query: query,
      session_id: sessionId
    }));
  };

  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);

    switch(data.type) {
      case 'start':
        console.log('会话开始:', data.session_id);
        break;

      case 'metadata':
        metadata = data;
        console.log('处理模式:', data.processing_mode);
        console.log('置信度:', data.confidence);
        break;

      case 'content':
        // 实时显示内容
        process.stdout.write(data.content);
        fullResponse += data.content;
        break;

      case 'source':
        console.log('\n来源:', data.source.file_name);
        break;

      case 'end':
        console.log('\n会话结束');
        console.log('总耗时:', data.total_time, '秒');
        ws.close();
        break;

      case 'error':
        console.error('错误:', data.error);
        ws.close();
        break;
    }
  };

  ws.onerror = (error) => {
    console.error('WebSocket错误:', error);
  };

  ws.onclose = () => {
    console.log('WebSocket连接已关闭');
  };
}

// 使用示例
connectWebSocket('什么是雇主责任险？', 'ws_js_001');
```

### 3. React Hook示例

```typescript
import { useState, useEffect } from 'react';

interface ChatResponse {
  response: string;
  processing_mode: string;
  metadata: {
    confidence: number;
    sources: Array<{
      file_name: string;
      relevance_score: number;
    }>;
  };
}

function useChat() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [response, setResponse] = useState<ChatResponse | null>(null);

  const chat = async (query: string, sessionId: string) => {
    setLoading(true);
    setError(null);

    try {
      const res = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query,
          session_id: sessionId
        })
      });

      if (!res.ok) {
        throw new Error(`HTTP error! status: ${res.status}`);
      }

      const data: ChatResponse = await res.json();
      setResponse(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  };

  return { chat, loading, error, response };
}

// 使用示例
function ChatComponent() {
  const { chat, loading, error, response } = useChat();

  const handleSubmit = () => {
    chat('什么是雇主责任险？', 'react_session_001');
  };

  return (
    <div>
      <button onClick={handleSubmit} disabled={loading}>
        {loading ? '查询中...' : '发送查询'}
      </button>

      {error && <div className="error">错误: {error}</div>}

      {response && (
        <div className="response">
          <h3>答案</h3>
          <p>{response.response}</p>
          <p>置信度: {response.metadata.confidence}</p>
        </div>
      )}
    </div>
  );
}
```

---

## cURL示例

### 1. 健康检查

```bash
curl -X GET http://localhost:8000/health
```

### 2. 简单查询

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "什么是雇主责任险？",
    "session_id": "curl_session_001"
  }'
```

### 3. 格式化输出（使用jq）

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "什么是雇主责任险？",
    "session_id": "curl_session_002"
  }' | jq '.'
```

### 4. 只提取答案

```bash
curl -s -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "什么是雇主责任险？",
    "session_id": "curl_session_003"
  }' | jq -r '.response'
```

### 5. 查看文档状态

```bash
curl -X GET http://localhost:8000/api/documents/status | jq '.'
```

### 6. 强制重新加载文档

```bash
curl -X POST http://localhost:8000/api/documents/reload \
  -H "Content-Type: application/json" \
  -d '{
    "force": true
  }' | jq '.'
```

### 7. 测试WebSocket（使用websocat）

```bash
# 安装websocat: https://github.com/vi/websocat

echo '{"query":"什么是雇主责任险？","session_id":"ws_curl_001"}' | \
  websocat ws://localhost:8000/api/chat/stream
```

---

## 错误处理

### HTTP状态码

| 状态码 | 说明 | 示例 |
|--------|------|------|
| 200 | 成功 | 查询成功完成 |
| 400 | 请求错误 | 缺少必需参数 |
| 422 | 验证错误 | 查询为空 |
| 500 | 服务器错误 | 内部处理错误 |
| 503 | 服务不可用 | Elasticsearch连接失败 |

### 错误响应格式

```json
{
  "detail": [
    {
      "type": "value_error.missing",
      "loc": ["body", "query"],
      "msg": "Field required",
      "input": {}
    }
  ]
}
```

### 错误处理示例

#### Python

```python
import requests
from requests.exceptions import HTTPError, ConnectionError, Timeout

def safe_chat_query(query, session_id):
    try:
        response = requests.post(
            'http://localhost:8000/api/chat',
            json={
                'query': query,
                'session_id': session_id
            },
            timeout=120  # 2分钟超时
        )
        response.raise_for_status()
        return response.json()

    except ConnectionError:
        return {'error': '无法连接到服务器，请检查服务是否运行'}

    except Timeout:
        return {'error': '请求超时，请稍后重试'}

    except HTTPError as e:
        if e.response.status_code == 422:
            return {'error': '请求参数错误'}
        elif e.response.status_code == 500:
            return {'error': '服务器内部错误'}
        else:
            return {'error': f'HTTP错误: {e.response.status_code}'}

    except Exception as e:
        return {'error': f'未知错误: {str(e)}'}
```

#### JavaScript

```javascript
async function safeChatQuery(query, sessionId) {
  try {
    const response = await fetch('http://localhost:8000/api/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        query: query,
        session_id: sessionId
      }),
      signal: AbortSignal.timeout(120000) // 2分钟超时
    });

    if (!response.ok) {
      switch(response.status) {
        case 422:
          throw new Error('请求参数错误');
        case 500:
          throw new Error('服务器内部错误');
        default:
          throw new Error(`HTTP错误: ${response.status}`);
      }
    }

    return await response.json();

  } catch (error) {
    if (error.name === 'AbortError') {
      return { error: '请求超时，请稍后重试' };
    } else if (error.message.includes('Failed to fetch')) {
      return { error: '无法连接到服务器，请检查服务是否运行' };
    } else {
      return { error: `错误: ${error.message}` };
    }
  }
}
```

---

## 最佳实践

### 1. 会话管理

```python
import uuid

# 为每个用户/会话生成唯一ID
session_id = str(uuid.uuid4())

# 在整个对话中使用相同的session_id
response1 = api_client.chat("什么是雇主责任险？", session_id)
response2 = api_client.chat("它有哪些特点？", session_id)
response3 = api_client.chat("如何购买？", session_id)
```

### 2. 超时设置

```python
# Reactive模式: 15-20秒
# Deliberative模式: 120秒

import requests

try:
    response = requests.post(
        'http://localhost:8000/api/chat',
        json={'query': query, 'session_id': session_id},
        timeout=120  # 设置超时
    )
except requests.Timeout:
    print("请求超时")
```

### 3. 重试机制

```python
import time
import requests

def chat_with_retry(query, session_id, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = requests.post(
                'http://localhost:8000/api/chat',
                json={'query': query, 'session_id': session_id},
                timeout=120
            )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            if attempt == max_retries - 1:
                raise

            wait_time = 2 ** attempt  # 指数退避
            print(f"请求失败，{wait_time}秒后重试...")
            time.sleep(wait_time)
```

### 4. 缓存响应

```python
import hashlib
import json
from functools import lru_cache

def get_cache_key(query):
    return hashlib.md5(query.encode()).hexdigest()

# 使用内存缓存
@lru_cache(maxsize=100)
def cached_chat(query, session_id):
    return api_client.chat(query, session_id)

# 或使用Redis（生产环境）
import redis

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def chat_with_cache(query, session_id):
    cache_key = get_cache_key(query)
    cached = redis_client.get(cache_key)

    if cached:
        return json.loads(cached)

    response = api_client.chat(query, session_id)
    redis_client.setex(cache_key, 3600, json.dumps(response))  # 缓存1小时
    return response
```

### 5. 流式处理大响应

```python
def stream_chat_response(query, session_id):
    """流式处理大响应，避免内存溢出"""
    full_response = []
    metadata = None

    for chunk in api_client.chat_stream(query, session_id):
        if chunk["type"] == "content":
            # 立即处理内容块
            full_response.append(chunk["content"])
            print(chunk["content"], end="", flush=True)

        elif chunk["type"] == "metadata":
            metadata = chunk

        elif chunk["type"] == "end":
            print(f"\n完成！总耗时: {chunk['total_time']:.2f}秒")
            break

    return {
        "response": "".join(full_response),
        "metadata": metadata
    }
```

### 6. 监控和日志

```python
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def monitored_chat(query, session_id):
    start_time = time.time()

    try:
        response = api_client.chat(query, session_id)
        elapsed = time.time() - start_time

        logger.info(f"查询成功 | 耗时: {elapsed:.2f}s | 模式: {response['processing_mode']}")

        return response

    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"查询失败 | 耗时: {elapsed:.2f}s | 错误: {e}")
        raise
```

### 7. 批量查询

```python
from concurrent.futures import ThreadPoolExecutor
import threading

def batch_chat(queries, max_workers=5):
    """批量并发查询"""
    results = {}
    lock = threading.Lock()

    def process_query(query):
        try:
            session_id = f"batch_{threading.get_ident()}"
            result = api_client.chat(query, session_id)

            with lock:
                results[query] = result
        except Exception as e:
            with lock:
                results[query] = {"error": str(e)}

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        executor.map(process_query, queries)

    return results

# 使用示例
queries = [
    "什么是雇主责任险？",
    "什么是团体意外险？",
    "什么是公众责任险？"
]

results = batch_chat(queries)
for query, result in results.items():
    print(f"查询: {query}")
    print(f"答案: {result.get('response', result.get('error'))}\n")
```

---

## 高级用法

### 1. 自定义处理模式

```python
# 虽然系统会自动判断，但你也可以通过问题措辞影响模式选择

# Reactive模式（快速回答）
reactive_query = "什么是雇主责任险？"

# Deliberative模式（深度分析）
deliberative_query = "对比分析雇主责任险和团体意外险的详细区别"
```

### 2. 获取报告

```python
# 发送深度分析查询
response = api_client.chat(
    query="请详细分析雇主责任险的特点",
    session_id="report_session_001"
)

# 检查是否生成报告
metadata = response.get("metadata", {})

if metadata.get("report_generation_async"):
    task_id = metadata.get("report_task_id")
    print(f"报告正在后台生成，任务ID: {task_id}")

    # 等待报告完成（可选）
    import time
    while True:
        status = api_client.get_report_status(task_id)
        if status["status"] == "completed":
            print(f"报告已生成: {status['filepath']}")
            break
        time.sleep(5)
```

### 3. WebSocket自动重连

```python
import asyncio
import websockets
import json

async def websocket_with_reconnect(query, session_id, max_retries=3):
    retry_count = 0

    while retry_count < max_retries:
        try:
            uri = "ws://localhost:8000/api/chat/stream"
            async with websockets.connect(uri) as ws:
                # 发送查询
                await ws.send(json.dumps({
                    "query": query,
                    "session_id": session_id
                }))

                # 接收响应
                async for message in ws:
                    data = json.loads(message)
                    yield data

                    if data.get("type") == "end":
                        return

        except (ConnectionRefusedError, websockets.exceptions.ConnectionClosed) as e:
            retry_count += 1
            if retry_count >= max_retries:
                raise
            print(f"连接断开，{2 ** retry_count}秒后重连...")
            await asyncio.sleep(2 ** retry_count)

# 使用示例
async def main():
    async for chunk in websocket_with_reconnect(
        "什么是雇主责任险？",
        "ws_reconnect_001"
    ):
        if chunk["type"] == "content":
            print(chunk["content"], end="", flush=True)

asyncio.run(main())
```

---

## 性能指标

### 预期响应时间

| 查询类型 | 处理模式 | 目标响应时间 | 优化后响应时间 |
|---------|---------|-------------|--------------|
| 简单事实查询 | Reactive | <15秒 | ~8秒 |
| 深度分析查询 | Deliberative | <120秒 | ~105秒 |

### 影响性能的因素

1. **查询复杂度**: 分析类查询比事实查询慢
2. **文档数量**: 更多文档 = 更慢的检索
3. **LLM模型**: qwen-turbo比qwen-plus快
4. **网络延迟**: API调用时间
5. **并发请求**: 高并发可能降低性能

---

## 常见问题

### Q: 如何选择使用REST还是WebSocket？

**A**:
- **使用REST**: 简单查询、不需要实时显示、集成到现有系统
- **使用WebSocket**: 需要实时显示、长时间响应、交互式界面

### Q: session_id的作用是什么？

**A**: session_id用于:
1. 多轮对话的上下文管理
2. 会话历史记录
3. 用户行为分析

建议为每个用户会话生成唯一的session_id。

### Q: 如何提高查询速度？

**A**:
1. 使用更快的LLM模型（qwen-turbo）
2. 优化Elasticsearch索引
3. 启用缓存
4. 减少检索的文档数量
5. 使用异步报告生成

### Q: 生产环境部署需要注意什么？

**A**:
1. 使用HTTPS而不是HTTP
2. 配置CORS白名单
3. 设置请求限流
4. 启用日志和监控
5. 配置负载均衡
6. 使用环境变量管理密钥

---

**最后更新**: 2026-03-12
**API版本**: 1.0
**文档版本**: 1.0
