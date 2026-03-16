# 部署文档

## 环境要求

### 硬件要求
- CPU: 4核以上
- 内存: 8GB以上
- 磁盘: 20GB以上

### 软件要求
- Python: 3.8-3.12（不支持3.13+）
- Elasticsearch: 8.x或9.x
- Redis: 6.x（可选，用于Celery）
- Git: 用于版本控制

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository_url>
cd Multi-file_Intelligent_Question_Answering_Agent
```

### 2. 创建Python虚拟环境

**Windows**:
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac**:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装Python依赖

```bash
# 升级pip
python -m pip install --upgrade pip

# 安装项目依赖
pip install -r requirements.txt
```

### 4. 安装Elasticsearch

#### Windows

1. 下载Elasticsearch
2. 解压到指定目录（如 `C:\elasticsearch-9.2.3`）
3. 配置 `config/elasticsearch.yml`:
```yaml
cluster.name: insurance-cluster
node.name: node-1
network.host: 0.0.0.0
http.port: 9200
```

4. 启动Elasticsearch:
```bash
cd C:\elasticsearch-9.2.3\bin
elasticsearch.bat
```

#### Linux

```bash
# 下载
wget https://artifacts.elastic.co/downloads/elasticsearch/elasticsearch-9.2.3-linux-x86_64.tar.gz

# 解压
tar -xzf elasticsearch-9.2.3-linux-x86_64.tar.gz
cd elasticsearch-9.2.3

# 启动
./bin/elasticsearch
```

### 5. 配置环境变量

创建 `.env` 文件：

```env
# DashScope API配置
DASHSCOPE_API_KEY=your_api_key_here

# Elasticsearch配置
ES_HOST=localhost
ES_PORT=9200
ES_INDEX=insurance_docs
ES_USERNAME=elastic
ES_PASSWORD=your_password

# FastAPI配置
APP_HOST=0.0.0.0
APP_PORT=8000

# 模型配置
MODEL_NAME=qwen-plus
MODEL_TEMPERATURE=0.7
EMBEDDING_MODEL=text-embedding-v4

# 邮件配置（可选）
MAIL_QQ_USERNAME=your_email@qq.com
MAIL_QQ_PASSWORD=your_auth_code

# SMTP配置
SMTP_SERVER=smtp.qq.com
SMTP_PORT=465
SMTP_USE_SSL=true
```

### 6. 初始化文档

```bash
# 加载文档到Elasticsearch
python scripts/load_documents.py
```

## 启动服务

### 开发环境

#### 方式1: 手动启动（推荐用于调试）

```bash
# 终端1: 启动Elasticsearch
elasticsearch.bat  # Windows
# 或
./bin/elasticsearch  # Linux/Mac

# 终端2: 启动FastAPI后端
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# 终端3: 启动Streamlit前端
streamlit run app.py
```

#### 方式2: 使用启动脚本

**Windows** (`start.bat`):
```batch
@echo off
echo 启动保险智能问答助手...

echo [1/3] 检查Elasticsearch...
tasklist | findstr elasticsearch >nul
if errorlevel 1 (
    echo Elasticsearch未运行，请先启动
    pause
    exit /b
)

echo [2/3] 启动FastAPI后端...
start "FastAPI Backend" cmd /k "python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000"

echo [3/3] 启动Streamlit前端...
timeout /t 3 /nobreak >nul
start "Streamlit Frontend" cmd /k "streamlit run app.py"

echo 所有服务已启动
echo FastAPI: http://localhost:8000
echo Streamlit: http://localhost:8501
pause
```

**Linux** (`start.sh`):
```bash
#!/bin/bash
echo "启动保险智能问答助手..."

# 检查Elasticsearch
if ! pgrep -x elasticsearch > /dev/null; then
    echo "Elasticsearch未运行，请先启动"
    exit 1
fi

# 启动FastAPI后端
echo "启动FastAPI后端..."
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# 等待后端启动
sleep 3

# 启动Streamlit前端
echo "启动Streamlit前端..."
streamlit run app.py &
FRONTEND_PID=$!

echo "所有服务已启动"
echo "FastAPI: http://localhost:8000"
echo "Streamlit: http://localhost:8501"

# 保存PID
echo $BACKEND_PID > .backend.pid
echo $FRONTEND_PID > .frontend.pid

echo "按Ctrl+C停止所有服务"

# 等待
wait
```

### 生产环境

#### 使用systemd（Linux）

创建 `/etc/systemd/system/insurance-backend.service`:

```ini
[Unit]
Description=Insurance QA Backend
After=network.target elasticsearch.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/project
Environment="PATH=/path/to/project/venv/bin"
ExecStart=/path/to/project/venv/bin/python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

创建 `/etc/systemd/system/insurance-frontend.service`:

```ini
[Unit]
Description=Insurance QA Frontend
After=network.target insurance-backend.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/project
Environment="PATH=/path/to/project/venv/bin"
ExecStart=/path/to/project/venv/bin/streamlit run app.py --server.port=8501
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务:
```bash
# 重载systemd配置
sudo systemctl daemon-reload

# 启用服务
sudo systemctl enable insurance-backend
sudo systemctl enable insurance-frontend

# 启动服务
sudo systemctl start insurance-backend
sudo systemctl start insurance-frontend

# 查看状态
sudo systemctl status insurance-backend
sudo systemctl status insurance-frontend
```

#### 使用Nginx反向代理

创建 `/etc/nginx/sites-available/insurance-qa`:

```nginx
upstream insurance_backend {
    server localhost:8000;
}

upstream insurance_frontend {
    server localhost:8501;
}

server {
    listen 80;
    server_name your-domain.com;

    # 前端
    location / {
        proxy_pass http://insurance_frontend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    # API
    location /api/ {
        proxy_pass http://insurance_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    # WebSocket
    location /api/chat/stream {
        proxy_pass http://insurance_backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # 健康检查
    location /health {
        proxy_pass http://insurance_backend;
        access_log off;
    }
}
```

启用配置:
```bash
sudo ln -s /etc/nginx/sites-available/insurance-qa /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Docker部署

#### Docker Compose

创建 `docker-compose.yml`:

```yaml
version: '3.8'

services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.11.0
    container_name: insurance_elasticsearch
    environment:
      - discovery.type=single-node
      - "ES_JAVA_OPTS=-Xms512m -Xmx512m"
      - xpack.security.enabled=false
    ports:
      - "9200:9200"
    volumes:
      - es_data:/usr/share/elasticsearch/data
    networks:
      - insurance_network

  backend:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: insurance_backend
    command: uvicorn api.main:app --host 0.0.0.0 --port 8000
    ports:
      - "8000:8000"
    environment:
      - ES_HOST=elasticsearch
      - ES_PORT=9200
    volumes:
      - ./storage:/app/storage
    depends_on:
      - elasticsearch
    networks:
      - insurance_network

  frontend:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: insurance_frontend
    command: streamlit run app.py --server.port=8501 --server.address=0.0.0.0
    ports:
      - "8501:8501"
    environment:
      - BACKEND_URL=http://backend:8000
    depends_on:
      - backend
    networks:
      - insurance_network

volumes:
  es_data:

networks:
  insurance_network:
    driver: bridge
```

创建 `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY . .

# 暴露端口
EXPOSE 8000 8501

# 默认命令
CMD ["python", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

启动Docker服务:
```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## 监控和日志

### 日志位置

- **FastAPI**: `logs/backend.log`
- **Streamlit**: `logs/frontend.log`
- **Elasticsearch**: `logs/elasticsearch.log`

### 日志配置

在 `config/settings.py` 中配置日志级别：

```python
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
LOG_FILE = "logs/backend.log"
```

### 监控指标

访问 http://localhost:8000/metrics 查看Prometheus指标（如果配置）。

## 备份和恢复

### 备份

```bash
# 备份Elasticsearch索引
curl -X PUT "localhost:9200/_snapshot/backup/snapshot_1?wait_for_completion=true"

# 备份报告文件
tar -czf reports_backup.tar.gz storage/reports/

# 备份配置文件
tar -czf config_backup.tar.gz .env config/
```

### 恢复

```bash
# 恢复Elasticsearch索引
curl -X POST "localhost:9200/_snapshot/backup/snapshot_1/_restore"

# 恢复报告文件
tar -xzf reports_backup.tar.gz

# 恢复配置文件
tar -xzf config_backup.tar.gz
```

## 安全建议

1. **使用HTTPS**: 在生产环境使用SSL证书
2. **API密钥管理**: 使用环境变量或密钥管理服务
3. **访问控制**: 配置防火墙和Nginx访问规则
4. **定期更新**: 保持依赖更新
5. **备份**: 定期备份数据和配置

## 性能优化

1. **Elasticsearch优化**
   - 调整分片数量
   - 优化索引映射
   - 使用缓存

2. **LLM优化**
   - 使用更快的模型
   - 批量处理
   - 异步调用

3. **应用优化**
   - 启用缓存
   - 使用CDN
   - 负载均衡

## 故障排查

### 常见问题

1. **Elasticsearch启动失败**
   - 检查Java版本
   - 检查内存配置
   - 查看日志

2. **FastAPI连接失败**
   - 检查端口占用
   - 检查防火墙
   - 查看后端日志

3. **性能问题**
   - 检查Elasticsearch索引
   - 优化LLM调用
   - 增加缓存

详见 `docs/TROUBLESHOOTING.md`。

## 更新部署

### 更新代码

```bash
# 拉取最新代码
git pull origin main

# 更新依赖
pip install -r requirements.txt

# 重启服务
sudo systemctl restart insurance-backend
sudo systemctl restart insurance-frontend
```

### 数据迁移

```bash
# 备份现有数据
python scripts/backup_data.py

# 运行迁移脚本
python scripts/migrate_data.py

# 验证迁移
python scripts/verify_migration.py
```

## 支持

如有问题，请查看：
- 故障排查文档: `docs/TROUBLESHOOTING.md`
- API使用示例: `docs/API_EXAMPLES.md`
- 性能基准: `docs/PERFORMANCE_BENCHMARK.md`

或提交Issue到项目仓库。
