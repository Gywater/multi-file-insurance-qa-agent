@echo off
chcp 65001 >nul
title 保险助手 - 停止服务

echo ========================================
echo 停止保险智能问答助手
echo ========================================
echo.

echo 正在查找并停止 FastAPI 和 Streamlit 进程...
echo.

REM 停止 uvicorn/FastAPI 进程
for /f "tokens=2" %%i in ('tasklist ^| findstr /i "python.exe" ^| findstr /i "uvicorn"') do (
    echo 停止 FastAPI 进程: %%i
    taskkill /F /PID %%i >nul 2>&1
)

REM 停止 streamlit 进程
for /f "tokens=2" %%i in ('tasklist ^| findstr /i "python.exe" ^| findstr /i "streamlit"') do (
    echo 停止 Streamlit 进程: %%i
    taskkill /F /PID %%i >nul 2>&1
)

REM 也尝试直接停止包含保险助手窗口名的进程
taskkill /FI "WINDOWTITLE eq 保险助手*" /F >nul 2>&1

echo.
echo ========================================
echo 服务已停止
echo ========================================
echo.
timeout /t 2 /nobreak >nul
