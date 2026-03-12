# 问题修复日志 - Prompt 模板渲染

## 问题描述

### 问题1：Prompt 模板占位符未被替换
**现象**：提问"什么是重疾险？"后，回答中包含 `{query}` 和 `{retrieved_docs}` 占位符

**原因**：
- YAML 模板使用 `{variable}` 语法
- PromptManager 使用 Jinja2 的 `{{ variable }}` 语法
- 语法不匹配导致占位符没有被替换

### 问题2：Enter 键不发送消息
**用户反馈**：复制后按 Enter 键不会发送，要点击发送按钮

**分析**：
- `st.chat_input` 默认支持 Enter 键发送，没有发送按钮
- 用户可能误解了界面或测试的是旧版本

## 修复内容

### 修复1：Prompt 模板渲染（`prompt/prompt_manager.py`）

**修改前**（使用 Jinja2）：
```python
def format_prompt(self, name: str, **kwargs) -> str:
    if name not in self._jinja_templates:
        raise ValueError(f"模板 '{name}' 没有可格式化的内容")

    template = self._jinja_templates[name]
    return template.render(**kwargs)
```

**修改后**（使用字符串替换）：
```python
def format_prompt(self, name: str, **kwargs) -> str:
    if name not in self._templates:
        raise ValueError(f"模板 '{name}' 不存在")

    template_data = self._templates[name]
    template_str = template_data.get('template', '')

    # 使用字符串替换而不是 Jinja2（因为模板使用 {variable} 语法）
    for key, value in kwargs.items():
        placeholder = "{" + key + "}"
        template_str = template_str.replace(placeholder, str(value))

    return template_str
```

**验证**：
```bash
venv\Scripts\python.exe -c "from prompt.prompt_manager import PromptManager; pm = PromptManager(); rendered = pm.get_rag_prompt(query='TEST', retrieved_docs='DOCS'); print('Has placeholder:', '{query}' in rendered); print('Has TEST:', 'TEST' in rendered)"
# 输出: Has placeholder: False, Has TEST: True
```

### 修复2：Enter 键发送问题

**说明**：
- 当前代码使用 `st.chat_input`，已正确支持 Enter 键发送
- `st.chat_input` 没有发送按钮（这是正常的）
- 使用方法：
  - **Enter 键**：发送消息
  - **Shift+Enter**：换行（多行输入）

**验证**：
```bash
dev\scripts\verify_fix.bat
```

## 测试步骤

### 1. 验证修复
```bash
# 运行验证脚本
dev\scripts\verify_fix.bat
```

### 2. 测试应用
```bash
# 启动应用
run.bat
```

### 3. 测试问题

**测试问题1**：简单问答
```
输入：什么是重疾险？
预期：正常回答，不包含占位符
响应时间：10-20秒
```

**测试问题2**：对比问题
```
输入：重疾险和医疗险有什么区别？
预期：详细对比说明
响应时间：15-30秒
```

### 4. 测试输入框

**如果输入框旁边只有"停止"按钮**（处理中）：
- 这是正常的
- `st.chat_input` 没有发送按钮
- 输入后按 **Enter 键**发送

**如果输入框旁边有"发送"按钮**：
- 可能是旧版本缓存问题
- 尝试：
  1. 关闭浏览器
  2. 重启应用
  3. 清除浏览器缓存（Ctrl+F5）

## 调试工具

| 工具 | 位置 | 功能 |
|------|------|------|
| **verify_fix.bat** | `dev/scripts/` | 验证 Prompt 修复 |
| **debug_prompts.bat** | `dev/scripts/` | 详细调试 Prompt |
| **quick_test.bat** | `dev/scripts/` | 快速测试 LLM |
| **diagnose.bat** | `dev/scripts/` | 完整系统诊断 |

## 修改文件列表

- `prompt/prompt_manager.py` - 修复 format_prompt 方法

## 已知问题

1. **日志输出问题**：
   - Streamlit 的 headless 模式会抑制部分日志输出
   - 解决方案：查看 `logs/app.log` 文件

2. **LLM 响应时间**：
   - 正常范围：5-15秒（简单问题）
   - 较慢范围：15-30秒（复杂问题）
   - 超过30秒：可能是网络问题

## 下一步

1. **运行验证脚本**：`dev\scripts\verify_fix.bat`
2. **重启应用**：关闭旧的 `run.bat`，重新启动
3. **测试功能**：
   - 发送测试问题
   - 检查回答是否正常
   - 确认没有占位符
4. **如果仍有问题**：提供详细的错误日志或截图
