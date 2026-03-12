# -*- coding: utf-8 -*-
"""
Prompt 测试启动器
"""
import sys
import subprocess
from pathlib import Path

# 设置控制台编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')

# 切换到项目根目录
project_root = Path(__file__).parent.parent.parent

print()
print("=" * 60)
print("保险智能问答助手 - Prompt 模板测试")
print("=" * 60)
print()

# 检查虚拟环境
venv_python = project_root / "venv" / "Scripts" / "python.exe"
if not venv_python.exists():
    print("[错误] 虚拟环境不存在！")
    print("请先运行: dev\\scripts\\setup_venv.bat")
    input("\n按回车键退出...")
    sys.exit(1)

print("[信息] 运行 Prompt 模板测试...")
print()

# 运行测试脚本
test_script = project_root / "scripts" / "test_prompts.py"
result = subprocess.run([str(venv_python), str(test_script)], cwd=project_root)

print()
input("按回车键退出...")

sys.exit(result.returncode)
