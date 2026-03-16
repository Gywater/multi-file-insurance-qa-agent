@echo off
chcp 65001 >nul
title 保险智能问答助手 - 启动脚本

echo ========================================
echo 保险智能问答助手 - 快速启动
echo ========================================
echo.

REM 检查虚拟环境
if not exist "venv\Scripts\activate.bat" (
    echo [错误] 未找到虚拟环境，请先创建虚拟环境
    pause
    exit /b 1
)

echo [1/4] 检查 Elasticsearch...
REM 使用端口检测（更可靠）
netstat -ano | findstr ":9200" | findstr "LISTENING" >nul 2>&1
if errorlevel 1 (
    echo [警告] Elasticsearch 似乎未运行（端口9200未监听）
    echo 请确保 Elasticsearch 已启动后再继续
    echo.
    choice /C YN /M "是否继续启动"
    if errorlevel 2 exit /b 1
) else (
    echo [成功] 检测到 Elasticsearch 正在运行（端口9200）
)

echo.
echo [2/4] 启动 FastAPI 后端...
start "保险助手 - FastAPI后端" cmd /k "cd /d %~dp0 && call venv\Scripts\activate.bat && python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000"

REM 等待后端启动
echo 等待后端启动...
timeout /t 5 /nobreak >nul

echo.
echo [3/4] 启动 Streamlit 前端...
start "保险助手 - Streamlit前端" cmd /k "cd /d %~dp0 && call venv\Scripts\activate.bat && set NO_PROXY=localhost,127.0.0.1,0.0.0.0 && set HTTP_PROXY= && set HTTPS_PROXY= && streamlit run app.py"

echo.
echo [4/4] 所有服务已启动！
echo.
echo ========================================
echo 服务地址：
echo   - Streamlit 前端: http://localhost:8501
echo   - FastAPI 文档:  http://localhost:8000/docs
echo   - 健康检查:      http://localhost:8000/health
echo ========================================
echo.
echo 提示：关闭窗口即可停止对应服务
echo.
pause
