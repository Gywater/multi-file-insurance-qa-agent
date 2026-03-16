@echo off
chcp 65001 >nul
title 保险助手 - Streamlit前端

echo ========================================
echo 启动 Streamlit 前端
echo ========================================
echo.

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 设置环境变量（禁用代理）
set NO_PROXY=localhost,127.0.0.1,0.0.0.0
set HTTP_PROXY=
set HTTPS_PROXY=

echo 正在启动 Streamlit 前端...
echo 访问地址: http://localhost:8501
echo.
echo 按 Ctrl+C 可停止服务
echo.

streamlit run app.py
