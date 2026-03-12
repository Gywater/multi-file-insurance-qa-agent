# 多文件智能问答保险助手

基于 **LlamaIndex + LangChain + LangGraph** 的多文件智能问答保险助手系统。

## 项目简介

本系统实现了以下核心功能：

- 📚 **RAG 检索**: 基于 LlamaIndex + Elasticsearch 的语义检索
- 🤖 **混合型 Agent**: 三层架构（反应式 + 协调 + 深思熟虑）
- 💬 **对话记忆**: 混合策略管理对话历史，支持长对话
- 🎨 **交互界面**: Streamlit 构建的现代化聊天界面
- 🔄 **增量更新**: 哈希值追踪的文档索引更新机制

## 技术栈

| 类别 | 技术 |
|-----|------|
| **框架** | LangGraph + LangChain + LlamaIndex |
| **LLM** | DashScope qwen-plus (qwen3.5-plus) |
| **Embedding** | DashScope text-embedding-v4 (1024维) |
| **数据库** | Elasticsearch 9.2.3 + ik 分词器 |
| **前端** | Streamlit |
| **API** | FastAPI + WebSocket |

## 环境要求

- **Python**: 3.11.x 或 3.12.x
- **Elasticsearch**: 9.2.3（本地部署）
- **DashScope API Key**: 需要申请阿里云通义千问 API

⚠️ **重要提示**: 请勿使用 Python 3.13 或 3.14，多个核心库不兼容。

## 快速开始（Windows 用户）

### 方式一：使用便捷脚本（推荐）

⭐ **最简单的方式，双击运行即可**

#### 步骤 1：配置环境变量

复制 `.env.example` 为 `.env`，填写必需的配置：

```bash
copy .env.example .env
```

编辑 `.env` 文件，填写：
- `DASHSCOPE_API_KEY`：从 [阿里云通义千问](https://dashscope.aliyun.com/) 获取
- `ELASTICSEARCH_USERNAME`：默认为 `elastic`
- `ELASTICSEARCH_PASSWORD`：您的 Elasticsearch 密码

#### 步骤 2：双击运行脚本

按顺序运行以下脚本（双击即可）：

1. **dev\scripts\setup_venv.bat** - 创建虚拟环境（已完成）
2. **dev\scripts\install.bat** - 安装项目依赖
3. **dev\scripts\verify_env.bat** - 验证环境配置

#### 步骤 3：查看验证结果

脚本会自动检查：
- ✅ Python 版本
- ✅ 依赖安装
- ✅ 环境变量
- ✅ Elasticsearch 连接
- ✅ DashScope API 连接

---

### 方式二：手动命令行操作

#### 步骤 1：创建并激活虚拟环境

```bash
# 已自动创建，激活虚拟环境
venv\Scripts\activate.bat
```

#### 步骤 2：安装依赖

```bash
# 升级 pip
python -m pip install --upgrade pip

# 安装项目依赖
pip install -r requirements.txt
```

#### 步骤 3：配置环境变量

```bash
# 复制环境变量模板
copy .env.example .env

# 编辑 .env 文件，填写必需配置
```

#### 步骤 4：验证环境

```bash
python scripts\verify_environment.py
```

### 6. 初始化文档索引（首次运行）

```bash
# 此步骤将在阶段 1 实现
python scripts/init_index.py
```

### 7. 启动前端界面

```bash
streamlit run frontend/app.py
```

### 8. 启动后端 API（可选）

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

## 项目结构

```
insurance-qa-agent/
├── config/              # 配置模块
├── prompts/             # Prompt 模板
├── rag/                 # RAG 检索系统
├── agents/              # Agent 工作流
├── tools/               # 工具模块
├── api/                 # FastAPI 后端
├── frontend/            # Streamlit 前端
├── utils/               # 工具函数
├── docs/                # 数据文件
├── storage/             # 持久化存储
├── scripts/             # 生产脚本工具
├── dev/                 # 开发辅助工具
│   ├── scripts/         # 开发脚本（setup_venv, install, verify）
│   └── temp/            # 临时测试文件
├── tests/               # 测试模块
├── venv/                # 虚拟环境（已创建）
├── .env.example         # 环境变量模板
├── requirements.txt     # 依赖清单
└── README.md            # 项目说明
```

## 开发计划

当前开发进度：

- [x] 阶段 0: 环境准备和项目初始化
- [ ] 阶段 1: RAG 检索系统
- [ ] 阶段 2: Prompt 模板设计
- [ ] 阶段 3: LangGraph 工作流
- [ ] 阶段 4: 对话记忆系统
- [ ] 阶段 5: 工具模块
- [ ] 阶段 6: Streamlit 前端
- [ ] 阶段 7: FastAPI 后端
- [ ] 阶段 8: 测试和优化

## 常见问题

### Q: Elasticsearch 连接失败？

**A**: 检查以下项目：
1. Elasticsearch 是否启动
2. 地址是否为 `https://localhost:9200`
3. 用户名和密码是否正确
4. 本地自签名证书需要在 `.env` 中设置 `ELASTICSEARCH_VERIFY_CERTS=false`

### Q: DashScope API 调用失败？

**A**: 检查以下项目：
1. API Key 是否正确
2. 是否有足够的配额
3. 网络连接是否正常

### Q: 依赖安装失败？

**A**: 推荐使用 Python 3.12，部分库在 3.13/3.14 上不兼容。

## 贡献指南

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

## 联系方式

如有问题，请提交 Issue。
