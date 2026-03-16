# 故障排查指南

本文档提供常见问题的诊断和解决方案。

## 目录

1. [启动问题](#启动问题)
2. [性能问题](#性能问题)
3. [功能问题](#功能问题)
4. [API问题](#api问题)
5. [依赖问题](#依赖问题)
6. [调试技术](#调试技术)
7. [帮助资源](#帮助资源)

---

## 启动问题

### FastAPI后端启动失败

#### 症状
```
ERROR: Error loading ASGI app. Attribute 'app' not found in module 'api.main'.
```

#### 可能原因和解决方案

**1. 模块导入错误**
```bash
# 检查工作目录
pwd  # 应该在项目根目录

# 检查api目录是否存在
ls api/
# 应该看到: __init__.py, main.py, routes/, models/

# 手动测试导入
python -c "from api.main import app; print('Import OK')"
```

**2. Python路径问题**
```bash
# 确保在项目根目录启动
cd /path/to/Multi-file_Intelligent_Question_Answering_Agent

# 设置PYTHONPATH（临时）
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# 启动后端
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

**3. 端口被占用**
```bash
# 检查端口8000是否被占用
# Windows:
netstat -ano | findstr :8000

# Linux/Mac:
lsof -i :8000

# 杀掉占用进程
# Windows:
taskkill /PID <PID> /F

# Linux/Mac:
kill -9 <PID>

# 或使用其他端口
python -m uvicorn api.main:app --port 8001
```

**4. 依赖缺失**
```bash
# 重新安装依赖
pip install -r requirements.txt

# 检查关键依赖
python -c "import fastapi; print('FastAPI:', fastapi.__version__)"
python -c "import langchain; print('LangChain:', langchain.__version__)"
python -c "import streamlit; print('Streamlit:', streamlit.__version__)"
```

---

### Elasticsearch连接失败

#### 症状
```
ConnectionError: ConnectionError(<urllib3.connection.HTTPConnection object at 0x...>): Failed to establish a new connection: [Errno 61] Connection refused
```

#### 可能原因和解决方案

**1. Elasticsearch未启动**
```bash
# 检查Elasticsearch进程
# Windows:
tasklist | findstr elasticsearch

# Linux/Mac:
ps aux | grep elasticsearch

# 启动Elasticsearch
# Windows:
cd C:\elasticsearch-9.2.3\bin
elasticsearch.bat

# Linux/Mac:
cd /path/to/elasticsearch-9.2.3
./bin/elasticsearch
```

**2. 端口配置错误**
```bash
# 检查Elasticsearch端口
curl http://localhost:9200

# 应该返回JSON响应
{
  "name" : "...",
  "cluster_name" : "...",
  "version" : { ... }
}

# 如果不是9200端口，更新.env
ES_PORT=9200  # 改为实际端口
```

**3. 认证配置错误**
```bash
# 检查Elasticsearch是否启用了认证
curl -u elastic:your_password http://localhost:9200

# 如果需要认证，更新.env
ES_USERNAME=elastic
ES_PASSWORD=your_password
```

**4. 网络问题**
```bash
# 测试连接
telnet localhost 9200

# 检查防火墙
# Windows:
netsh advfirewall firewall show rule name=all | findstr 9200

# Linux:
sudo iptables -L -n | grep 9200
```

---

### Streamlit前端启动失败

#### 症状
```
AttributeError: module 'streamlit' has no attribute 'beta_'
```

#### 可能原因和解决方案

**1. Streamlit版本过旧**
```bash
# 升级Streamlit
pip install --upgrade streamlit

# 检查版本
python -c "import streamlit; print(streamlit.__version__)"

# 应该 >= 1.20.0
```

**2. 配置文件错误**
```bash
# 检查.streamlit/config.toml
ls .streamlit/

# 如果配置有误，删除配置文件
mv .streamlit/config.toml .streamlit/config.toml.bak

# Streamlit会使用默认配置重新启动
```

**3. 端口冲突**
```bash
# 使用其他端口
streamlit run app.py --server.port=8502
```

---

## 性能问题

### 查询响应缓慢

#### 症状
- 简单查询响应时间 > 15秒
- 深度分析响应时间 > 120秒

#### 诊断步骤

**1. 检查处理模式**
```python
# 在响应中查看processing_mode
{
  "processing_mode": "deliberative",  # 或 "reactive"
  "response_time": 105.42
}
```

**2. 检查Elasticsearch性能**
```bash
# 查看索引统计
curl http://localhost:9200/insurance_docs/_stats

# 查看搜索性能
curl -X GET "localhost:9200/insurance_docs/_search?pretty" -H 'Content-Type: application/json' -d'
{
  "size": 0,
  "aggs": {
    "avg_score": {
      "avg": { "field": "_score" }
    }
  }
}'
```

**3. 检查LLM调用时间**
```python
# 在日志中搜索LLM调用时间
grep "LLM调用" logs/backend.log

# 示例输出:
# [2024-01-15 10:23:45] LLM调用耗时: 45.2s
```

#### 优化方案

**1. 优化Elasticsearch索引**
```python
# 增加分片数量（在scripts/load_documents.py中）
index_settings = {
    "settings": {
        "number_of_shards": 3,  # 增加分片
        "number_of_replicas": 1
    }
}
```

**2. 使用更快的LLM模型**
```env
# 在.env中
MODEL_NAME=qwen-turbo  # 使用更快的模型
```

**3. 启用缓存**
```python
# 在config/settings.py中
ENABLE_CACHE = True
CACHE_TTL = 3600  # 缓存1小时
```

**4. 异步报告生成**
```python
# 已在agents/nodes/recommend.py中实现
# 确保使用的是最新版本
# 检查metadata中是否有report_generation_async
```

---

### Elasticsearch内存不足

#### 症状
```
OutOfMemoryError: Java heap space
```

#### 解决方案

**1. 增加Elasticsearch堆内存**
```bash
# 编辑config/jvm.options
# Windows: C:\elasticsearch-9.2.3\config\jvm.options
# Linux: /path/to/elasticsearch/config/jvm.options

# 修改或添加:
-Xms2g
-Xmx2g  # 最大不超过物理内存的50%

# 重启Elasticsearch
```

**2. 限制字段数量**
```python
# 在scripts/load_documents.py中限制文档字段
doc_body = {
    "text": text[:5000],  # 限制文本长度
    "metadata": metadata,
    "timestamp": datetime.now().isoformat()
}
```

---

## 功能问题

### 报告生成失败

#### 症状
```
KeyError: 'report_filepath'
FileNotFoundError: [Errno 2] No such file or directory: 'storage/reports/...'
```

#### 诊断步骤

**1. 检查报告目录**
```bash
# 检查目录是否存在
ls -la storage/reports/

# 创建目录
mkdir -p storage/reports
```

**2. 检查异步报告生成状态**
```python
# 查看响应中的metadata
{
  "metadata": {
    "report_generation_async": true,
    "report_generation_status": "pending",
    "report_task_id": "a1b2c3d4"
  }
}

# 如果status是pending，检查后台日志
tail -f logs/backend.log | grep "报告任务"
```

**3. 手动测试报告生成**
```python
from tools.report_tool import generate_report

result = generate_report.invoke({
    "question": "测试问题",
    "answer": "测试答案",
    "sources": ["test.txt"],
    "output_format": "markdown",
    "filename": "test_report.md"
})

print(result)
```

#### 解决方案

**1. 同步报告生成（备用方案）**
```python
# 在agents/nodes/recommend.py中临时禁用异步
# 注释掉异步调用，使用同步方式
report_result = generate_report.invoke(report_params)
```

**2. 检查线程池状态**
```python
# 查看ThreadPoolExecutor状态
import sys
from agents.nodes.recommend import _report_executor

print(f"活跃线程: {_report_executor._threads}")
print(f"任务队列: {_report_executor._work_queue.qsize()}")
```

---

### 邮件发送失败

#### 症状
```
smtplib.SMTPAuthenticationError: (535, b'Error: authentication failed')
```

#### 诊断步骤

**1. 检查邮件配置**
```bash
# 查看.env中的邮件配置
grep MAIL .env

# 应该包含:
# MAIL_QQ_USERNAME=your_email@qq.com
# MAIL_QQ_PASSWORD=your_auth_code
```

**2. 测试SMTP连接**
```python
import smtplib
from config.settings import get_settings

settings = get_settings()

try:
    server = smtplib.SMTP_SSL(settings.smtp_server, settings.smtp_port)
    server.login(settings.mail_qq_username, settings.mail_qq_password)
    print("SMTP连接成功")
    server.quit()
except Exception as e:
    print(f"SMTP连接失败: {e}")
```

#### 解决方案

**1. 使用授权码（QQ邮箱）**
```
QQ邮箱需要使用授权码，不是登录密码

获取步骤:
1. 登录QQ邮箱网页版
2. 设置 -> 账户
3. 开启SMTP服务
4. 生成授权码
5. 将授权码填入MAIL_QQ_PASSWORD
```

**2. 检查SMTP设置**
```env
# 确保SMTP配置正确
SMTP_SERVER=smtp.qq.com
SMTP_PORT=465
SMTP_USE_SSL=true
```

**3. 测试邮件发送**
```python
from tools.email_tool import send_email

result = send_email.invoke({
    "recipient": "your_email@qq.com",
    "subject": "测试邮件",
    "content": "这是一封测试邮件",
    "attachments": None
})

print(result)
```

---

## API问题

### CORS错误

#### 症状
```
Access to XMLHttpRequest at 'http://localhost:8000/api/chat' from origin 'http://localhost:8501' has been blocked by CORS policy
```

#### 解决方案

**1. 检查CORS中间件配置**
```python
# 在api/main.py中检查
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**2. 测试CORS配置**
```bash
curl -X GET "http://localhost:8000/health" \
  -H "Origin: http://localhost:8501" \
  -H "Access-Control-Request-Method: GET" \
  -v

# 检查响应头中是否有:
# Access-Control-Allow-Origin: http://localhost:8501
```

**3. 临时允许所有源（仅开发环境）**
```python
# 仅用于开发测试
allow_origins=["*"]
```

---

### WebSocket连接失败

#### 症状
```
WebSocket connection to 'ws://localhost:8000/api/chat/stream' failed
```

#### 诊断步骤

**1. 检查WebSocket端点**
```bash
# 使用websocat测试（如果已安装）
websocat ws://localhost:8000/api/chat/stream

# 或使用Python测试
import asyncio
import websockets

async def test_ws():
    uri = "ws://localhost:8000/api/chat/stream"
    async with websockets.connect(uri) as ws:
        print("WebSocket连接成功")

asyncio.run(test_ws())
```

**2. 检查反向代理配置**
```nginx
# Nginx需要特别配置WebSocket
location /api/chat/stream {
    proxy_pass http://insurance_backend;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_read_timeout 3600s;
    proxy_send_timeout 3600s;
}
```

#### 解决方案

**1. 增加超时时间**
```python
# 在api/main.py中
@app.websocket("/api/chat/stream")
async def websocket_chat(websocket: WebSocket):
    await websocket.accept()
    try:
        # 增加超时处理
        while True:
            data = await asyncio.wait_for(
                websocket.receive_json(),
                timeout=300.0  # 5分钟超时
            )
            # ... 处理逻辑
    except asyncio.TimeoutError:
        await websocket.close()
```

**2. 检查防火墙**
```bash
# 确保WebSocket端口未被阻止
# Windows:
netsh advfirewall firewall show rule name=all | findstr 8000

# Linux:
sudo ufw status
```

---

## 依赖问题

### 依赖版本冲突

#### 症状
```
ImportError: cannot import name 'HTMLResponse' from 'fastapi.responses'
ModuleNotFoundError: No module named 'langchain_community'
```

#### 解决方案

**1. 检查依赖版本**
```bash
pip list | grep -E "(fastapi|langchain|streamlit)"

# 输出示例:
# fastapi                    0.104.1
# langchain                  0.1.0
# langchain-community        0.0.10
# streamlit                  1.29.0
```

**2. 清理并重新安装**
```bash
# 卸载所有依赖
pip freeze > requirements_backup.txt
pip uninstall -y -r requirements_backup.txt

# 重新安装
pip install -r requirements.txt

# 或使用虚拟环境
rm -rf venv
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**3. 锁定依赖版本**
```bash
# 生成精确版本
pip freeze > requirements.lock

# 使用锁定版本安装
pip install -r requirements.lock
```

---

### Python版本不兼容

#### 症状
```
SyntaxError: PEP 596 feature requires Python 3.9+
ModuleNotFoundError: No module named 'typing_extensions'
```

#### 解决方案

**1. 检查Python版本**
```bash
python --version
# 应该是 3.8-3.12

# 如果是3.13+，需要降级
```

**2. 使用pyenv管理多版本（Linux/Mac）**
```bash
# 安装pyenv
curl https://pyenv.run | bash

# 安装Python 3.11
pyenv install 3.11.7
pyenv local 3.11.7

# 验证
python --version
```

**3. 使用conda（跨平台）**
```bash
# 创建Python 3.11环境
conda create -n insurance-qa python=3.11
conda activate insurance-qa

# 安装依赖
pip install -r requirements.txt
```

---

## 调试技术

### 启用详细日志

**1. 修改日志级别**
```python
# 在config/settings.py中
LOG_LEVEL = "DEBUG"  # 改为DEBUG

# 或在.env中
LOG_LEVEL=DEBUG
```

**2. 查看实时日志**
```bash
# Linux/Mac:
tail -f logs/backend.log

# Windows (PowerShell):
Get-Content logs/backend.log -Wait

# 或使用所有日志:
tail -f logs/*.log
```

**3. 搜索特定错误**
```bash
# 搜索错误日志
grep ERROR logs/backend.log

# 搜索LLM调用
grep "LLM调用" logs/backend.log

# 搜索报告生成
grep "报告" logs/backend.log
```

---

### 使用调试工具

**1. Python调试器**
```python
# 在代码中插入断点
import pdb; pdb.set_trace()

# 或使用ipdb（如果已安装）
import ipdb; ipdb.set_trace()
```

**2. FastAPI调试模式**
```bash
# 启用自动重载和详细错误
uvicorn api.main:app --reload --log-level debug
```

**3. Streamlit调试**
```python
# 在app.py中添加
import streamlit as st

# 显示调试信息
st.write({"debug": st.session_state})
```

---

### 性能分析

**1. 使用Python Profiler**
```python
import cProfile
import pstats

def profile_function():
    # 你的函数
    pass

# 分析性能
profiler = cProfile.Profile()
profiler.enable()
profile_function()
profiler.disable()

# 查看结果
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)  # 显示前10个最慢的函数
```

**2. 检查Elasticsearch查询性能**
```bash
# 使用explain API
curl -X GET "localhost:9200/insurance_docs/_search?pretty" -H 'Content-Type: application/json' -d'
{
  "query": {
    "match": {
      "text": "雇主责任险"
    }
  },
  "explain": true
}'
```

**3. 监控LLM API调用**
```python
# 在utils/llm_client.py中添加计时
import time

start_time = time.time()
response = llm.invoke(...)
elapsed_time = time.time() - start_time

log(f"LLM调用耗时: {elapsed_time:.2f}s")
```

---

## 帮助资源

### 日志位置

```
项目根目录/
├── logs/
│   ├── backend.log      # FastAPI后端日志
│   ├── frontend.log     # Streamlit前端日志
│   └── elasticsearch.log # Elasticsearch日志
└── storage/
    └── reports/         # 生成的报告
```

### 测试工具

**1. 运行单元测试**
```bash
# 运行所有单元测试
pytest tests/test_unit/ -v

# 运行特定测试
pytest tests/test_unit/test_frontend_clients.py -v

# 查看详细输出
pytest tests/test_unit/ -v -s
```

**2. 运行集成测试**
```bash
# 运行所有集成测试
pytest tests/test_integration/ -v

# 跳过需要后端的测试
pytest tests/test_integration/ -m "not requires_backend"
```

**3. 运行性能测试**
```bash
# 运行性能基准测试
pytest tests/test_performance/ -v

# 查看性能报告
pytest tests/test_performance/ -v --html=perf_report.html
```

---

### 提交问题

如果以上方法都无法解决问题，请按以下步骤提交Issue:

**1. 收集诊断信息**
```bash
# 创建诊断报告
python scripts/diagnose.py > diagnostics.txt

# 或手动收集:
echo "=== Python版本 ===" >> diagnostics.txt
python --version >> diagnostics.txt

echo "=== 依赖版本 ===" >> diagnostics.txt
pip list >> diagnostics.txt

echo "=== 最近的错误日志 ===" >> diagnostics.txt
tail -n 50 logs/backend.log >> diagnostics.txt
```

**2. 提交到项目仓库**
- GitHub: `https://github.com/your-repo/issues`
- 附上diagnostics.txt
- 描述复现步骤
- 提供完整的错误堆栈

---

### 联系支持

- 文档: `docs/` 目录
- 部署指南: `docs/DEPLOYMENT.md`
- API文档: `docs/API_EXAMPLES.md`
- 性能基准: `docs/PERFORMANCE_BENCHMARK.md`

---

## 快速诊断清单

遇到问题时，按此清单检查：

- [ ] Python版本是否为3.8-3.12？
- [ ] 所有依赖是否已安装？(`pip list`)
- [ ] Elasticsearch是否正在运行？(`curl http://localhost:9200`)
- [ ] FastAPI后端是否正在运行？(`curl http://localhost:8000/health`)
- [ ] 端口是否被占用？(`lsof -i :8000` 或 `netstat -ano | findstr :8000`)
- [ ] .env文件是否配置正确？
- [ ] 日志文件中是否有错误信息？(`tail -f logs/backend.log`)
- [ ] 是否有足够的内存和磁盘空间？
- [ ] 防火墙是否阻止了连接？
- [ ] DASHSCOPE_API_KEY是否有效？

---

## 常见错误码

| 错误码 | 说明 | 解决方案 |
|--------|------|----------|
| 401 | 认证失败 | 检查API密钥配置 |
| 404 | 资源未找到 | 检查API端点URL |
| 422 | 请求参数错误 | 检查请求体格式 |
| 500 | 服务器内部错误 | 查看后端日志 |
| 503 | 服务不可用 | 检查Elasticsearch和Redis连接 |
| 504 | 网关超时 | 增加超时时间或优化查询 |

---

**最后更新**: 2026-03-12
**文档版本**: 1.0
