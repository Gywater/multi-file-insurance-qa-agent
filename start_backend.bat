@echo off
chcp 65001 >nul
title 保险助手 - FastAPI后端

echo ========================================
echo 启动 FastAPI 后端
echo ========================================
echo.

REM 激活虚拟环境
call venv\Scripts\activate.bat

echo 正在启动 FastAPI 后端...
echo 监听地址: http://0.0.0.0:8000
echo API 文档: http://localhost:8000/docs
echo.
echo 按 Ctrl+C 可停止服务
echo.

python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
