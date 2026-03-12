# -*- coding: utf-8 -*-
"""
初始化索引菜单脚本
"""
import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))


def check_venv():
    """检查虚拟环境是否存在"""
    venv_python = project_root / "venv" / "Scripts" / "python.exe"
    if not venv_python.exists():
        print("[错误] 虚拟环境不存在！")
        print("请先运行: dev\\scripts\\setup_venv.bat")
        input("\n按回车键退出...")
        return False
    return True


def run_init(mode="normal"):
    """运行初始化脚本"""
    import subprocess

    init_script = project_root / "scripts" / "init_index.py"

    cmd = [str(project_root / "venv" / "Scripts" / "python.exe"), str(init_script)]

    if mode == "incremental":
        cmd.append("--incremental")
    elif mode == "force":
        cmd.append("--force")

    print(f"\n[执行命令] {' '.join(cmd)}\n")

    subprocess.run(cmd, cwd=project_root)


def main():
    """主菜单"""
    # 设置控制台编码
    import sys
    import io
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
        sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')

    print()
    print("=" * 60)
    print("保险智能问答助手 - 初始化 RAG 索引")
    print("=" * 60)
    print()

    if not check_venv():
        return

    print("[信息] 使用虚拟环境 Python")
    print()

    while True:
        print("请选择操作:")
        print()
        print("1. 首次初始化（创建索引）")
        print("2. 增量更新（只处理变更的文件）")
        print("3. 强制重建（删除现有索引并重新创建）")
        print("4. 退出")
        print()

        choice = input("请输入选项 (1-4): ").strip()

        if choice == "1":
            print()
            print("[模式] 首次初始化")
            print()
            run_init(mode="normal")
            break

        elif choice == "2":
            print()
            print("[模式] 增量更新")
            print()
            run_init(mode="incremental")
            break

        elif choice == "3":
            print()
            print("[模式] 强制重建")
            print()
            confirm = input("确认执行？ (Y/N): ").strip().upper()
            if confirm == "Y":
                run_init(mode="force")
            else:
                print("已取消")
            break

        elif choice == "4":
            print()
            print("已退出")
            break

        else:
            print()
            print("无效选项，请重新输入")
            print()

    input("\n按回车键退出...")


if __name__ == "__main__":
    main()
