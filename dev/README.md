# 开发辅助工具目录

本目录包含开发和测试阶段的辅助工具，便于统一管理和清理。

## 目录结构

```
dev/
├── scripts/           # 开发脚本
│   ├── setup_venv.bat      # 创建虚拟环境
│   ├── install.bat         # 安装依赖
│   └── verify_env.bat      # 验证环境
│
└── temp/             # 临时测试文件
    └── .gitkeep
```

## 使用说明

### 开发脚本

**创建虚拟环境：**
```bash
dev\scripts\setup_venv.bat
```

**安装依赖：**
```bash
dev\scripts\install.bat
```

**验证环境：**
```bash
dev\scripts\verify_env.bat
```

### 临时文件目录

`dev/temp/` 用于存放：
- 临时测试脚本
- 实验性代码
- 调试输出文件
- 其他临时文件

⚠️ **注意：** 此目录下的文件不会被提交到版本控制。

## 清理指南

开发完成后，可以选择性清理：
- 保留 `dev/scripts/`：方便后续开发使用
- 清空 `dev/temp/`：删除所有临时测试文件
- 删除整个 `dev/`：项目上线后可完全删除

## Git 配置

`dev/` 目录已添加到 `.gitignore`，除说明文件外不会被提交。
