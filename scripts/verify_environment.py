"""
环境验证脚本
用于验证项目环境配置是否正确
"""
import os
import sys


def check_python_version():
    """检查 Python 版本"""
    print("=" * 60)
    print("检查 Python 版本...")
    print("=" * 60)

    version = sys.version_info
    print(f"当前 Python 版本: {version.major}.{version.minor}.{version.micro}")

    if version.major == 3 and version.minor >= 11 and version.minor <= 12:
        print("✅ Python 版本符合要求 (3.11.x 或 3.12.x)")
        return True
    else:
        print("⚠️  警告: 推荐使用 Python 3.11.x 或 3.12.x")
        print(f"   当前版本 {version.major}.{version.minor}.{version.micro} 可能存在兼容性问题")
        return False


def check_dependencies():
    """检查关键依赖是否安装"""
    print("\n" + "=" * 60)
    print("检查关键依赖...")
    print("=" * 60)

    required_packages = [
        "langchain",
        "langchain_community",
        "langgraph",
        "llama_index",
        "elasticsearch",
        "dashscope",
        "streamlit",
        "fastapi",
    ]

    missing_packages = []

    for package in required_packages:
        try:
            if package == "langchain_community":
                __import__("langchain_community")
            elif package == "llama_index":
                __import__("llama_index")
            else:
                __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - 未安装")
            missing_packages.append(package)

    if missing_packages:
        print(f"\n⚠️  缺少 {len(missing_packages)} 个依赖包")
        print("请运行: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ 所有关键依赖已安装")
        return True


def check_env_file():
    """检查 .env 文件"""
    print("\n" + "=" * 60)
    print("检查环境变量配置...")
    print("=" * 60)

    env_file = ".env"
    env_example = ".env.example"

    if not os.path.exists(env_file):
        if os.path.exists(env_example):
            print(f"⚠️  未找到 {env_file}")
            print(f"   请复制 {env_example} 为 {env_file} 并填写配置:")
            print(f"   copy {env_example} {env_file}")
            return False
        else:
            print(f"❌ 未找到 {env_example}")
            return False

    print(f"✅ 找到 {env_file}")

    # 检查关键环境变量
    from dotenv import load_dotenv
    load_dotenv()

    required_vars = [
        ("DASHSCOPE_API_KEY", "DashScope API Key"),
        ("ELASTICSEARCH_USERNAME", "Elasticsearch 用户名"),
        ("ELASTICSEARCH_PASSWORD", "Elasticsearch 密码"),
    ]

    missing_vars = []

    for var, desc in required_vars:
        value = os.getenv(var)
        if not value or value.startswith("your_"):
            print(f"⚠️  {desc} ({var}) 未配置")
            missing_vars.append(var)
        else:
            # 隐藏敏感信息
            masked_value = value[:4] + "****" + value[-4:] if len(value) > 8 else "****"
            print(f"✅ {desc}: {masked_value}")

    if missing_vars:
        print(f"\n⚠️  请在 .env 文件中配置以上环境变量")
        return False

    return True


def check_elasticsearch_connection():
    """检查 Elasticsearch 连接"""
    print("\n" + "=" * 60)
    print("检查 Elasticsearch 连接...")
    print("=" * 60)

    try:
        from dotenv import load_dotenv
        load_dotenv()

        from elasticsearch import Elasticsearch
        from config.settings import get_settings

        settings = get_settings()

        # 构建 ES 客户端
        es_client = Elasticsearch(
            [settings.elasticsearch_host],
            basic_auth=(
                settings.elasticsearch_username,
                settings.elasticsearch_password
            ),
            verify_certs=settings.elasticsearch_verify_certs,
            ssl_show_warn=False
        )

        # 测试连接
        if es_client.ping():
            info = es_client.info()
            version = info["version"]["number"]
            print(f"✅ Elasticsearch 连接成功")
            print(f"   版本: {version}")
            return True
        else:
            print("❌ Elasticsearch 连接失败")
            print("   请检查:")
            print("   1. Elasticsearch 是否启动")
            print("   2. 地址和端口是否正确")
            print("   3. 用户名和密码是否正确")
            return False

    except Exception as e:
        print(f"❌ Elasticsearch 连接错误: {e}")
        return False


def check_dashscope_api():
    """检查 DashScope API"""
    print("\n" + "=" * 60)
    print("检查 DashScope API...")
    print("=" * 60)

    try:
        from dotenv import load_dotenv
        load_dotenv()

        import dashscope
        from config.settings import get_settings

        settings = get_settings()

        # 测试 LLM 调用
        from dashscope import Generation

        response = Generation.call(
            model=settings.llm_model,
            prompt='测试消息，请回复"OK"',
            api_key=settings.dashscope_api_key,
            max_tokens=10
        )

        if response.status_code == 200:
            print(f"✅ DashScope API 连接成功")
            print(f"   LLM 模型: {settings.llm_model}")
            return True
        else:
            print(f"❌ DashScope API 调用失败")
            print(f"   状态码: {response.status_code}")
            print(f"   错误信息: {response.message}")
            return False

    except Exception as e:
        print(f"❌ DashScope API 连接错误: {e}")
        return False


def check_directory_structure():
    """检查目录结构"""
    print("\n" + "=" * 60)
    print("检查项目目录结构...")
    print("=" * 60)

    required_dirs = [
        "config",
        "prompts",
        "rag",
        "agents",
        "agents/nodes",
        "agents/memory",
        "tools",
        "api",
        "api/routes",
        "frontend",
        "frontend/components",
        "utils",
        "docs",
        "storage",
        "storage/index",
        "storage/reports",
        "tests",
    ]

    missing_dirs = []

    for dir_path in required_dirs:
        if os.path.isdir(dir_path):
            print(f"✅ {dir_path}/")
        else:
            print(f"❌ {dir_path}/ - 不存在")
            missing_dirs.append(dir_path)

    if missing_dirs:
        print(f"\n⚠️  缺少 {len(missing_dirs)} 个目录")
        return False
    else:
        print("\n✅ 项目目录结构完整")
        return True


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("保险智能问答助手 - 环境验证")
    print("=" * 60)

    results = []

    # 执行各项检查
    results.append(("Python 版本", check_python_version()))
    results.append(("依赖安装", check_dependencies()))
    results.append(("环境变量", check_env_file()))
    results.append(("目录结构", check_directory_structure()))

    # 仅在环境变量配置正确时检查外部服务
    if results[2][1]:  # 环境变量检查通过
        results.append(("Elasticsearch", check_elasticsearch_connection()))
        results.append(("DashScope API", check_dashscope_api()))

    # 汇总结果
    print("\n" + "=" * 60)
    print("验证结果汇总")
    print("=" * 60)

    passed = 0
    failed = 0

    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1

    print("\n" + "=" * 60)
    print(f"总计: {passed} 项通过, {failed} 项失败")
    print("=" * 60)

    if failed == 0:
        print("\n🎉 环境验证通过！可以开始开发。")
        return 0
    else:
        print("\n⚠️  请解决上述问题后继续开发。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
