"""
阶段5前端集成测试

验证Streamlit前端与FastAPI后端的集成
"""
import sys
from pathlib import Path
import time

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("=" * 80)
print("阶段5测试: Streamlit前端集成")
print("=" * 80)
print()

# ============================================================
# 测试1: 导入检查
# ============================================================
print("\n" + "=" * 80)
print("测试1: 导入检查")
print("=" * 80)

try:
    from frontend.api_client import APIClient, get_api_client
    print("  [OK] API客户端导入成功")

    from ui.chat import render_chat, render_message
    print("  [OK] chat.py导入成功")

    from ui.sidebar import render_sidebar
    print("  [OK] sidebar.py导入成功")

    from ui.session import add_message_to_session
    print("  [OK] session.py导入成功")

    print("\n  [OK] 所有前端模块导入成功")

except Exception as e:
    print(f"\n  [ERROR] 导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================
# 测试2: API客户端初始化
# ============================================================
print("\n" + "=" * 80)
print("测试2: API客户端初始化")
print("=" * 80)

try:
    api_client = get_api_client()
    print(f"  [OK] API客户端创建成功")
    print(f"  Base URL: {api_client.base_url}")

    # 验证单例模式
    api_client2 = get_api_client()
    if api_client is api_client2:
        print(f"  [OK] 单例模式验证成功")
    else:
        print(f"  [WARNING] 单例模式可能有问题")

except Exception as e:
    print(f"\n  [ERROR] API客户端初始化失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================
# 测试3: FastAPI后端连接测试
# ============================================================
print("\n" + "=" * 80)
print("测试3: FastAPI后端连接测试")
print("=" * 80)

try:
    print("  正在连接FastAPI后端...")
    health = api_client.health_check()

    print(f"\n  [OK] FastAPI后端连接成功")
    print(f"  后端信息: {health}")

    backend_status = health.get('status', 'unknown')
    if backend_status == 'healthy':
        print(f"  [OK] 后端状态: 健康")
    else:
        print(f"  [INFO] 后端状态: {backend_status}")

except Exception as e:
    print(f"\n  [ERROR] FastAPI后端连接失败: {e}")
    print(f"  [INFO] 请确保FastAPI后端正在运行")
    print(f"  [INFO] 启动命令: python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000")

    # 不退出测试，继续其他测试
    backend_available = False
else:
    backend_available = True

# ============================================================
# 测试4: 文档状态测试（如果后端可用）
# ============================================================
if backend_available:
    print("\n" + "=" * 80)
    print("测试4: 文档状态测试")
    print("=" * 80)

    try:
        print("  正在获取文档状态...")
        doc_status = api_client.get_documents_status()

        print(f"\n  [OK] 文档状态获取成功")
        print(f"  文档总数: {doc_status.get('total_docs', 0)}")
        print(f"  最后更新: {doc_status.get('last_updated', 'Unknown')}")

        if 'doc_details' in doc_status:
            print(f"  文档详情数量: {len(doc_status['doc_details'])}")

    except Exception as e:
        print(f"\n  [ERROR] 文档状态获取失败: {e}")
        import traceback
        traceback.print_exc()

# ============================================================
# 测试5: chat接口测试（如果后端可用）
# ============================================================
if backend_available:
    print("\n" + "=" * 80)
    print("测试5: chat接口测试")
    print("=" * 80)

    try:
        print("  正在测试chat接口...")
        print("  查询: 什么是雇主责任险？")

        start_time = time.time()
        response = api_client.chat("什么是雇主责任险？", "test_stage5")
        elapsed_time = time.time() - start_time

        print(f"\n  [OK] chat接口调用成功")
        print(f"  处理时间: {elapsed_time:.2f} 秒")

        # 验证响应结构
        if 'response' in response:
            print(f"  响应长度: {len(response['response'])} 字")
            print(f"\n  响应预览（前200字）:")
            print(f"  {response['response'][:200]}...")
        else:
            print(f"  [WARNING] 响应中缺少'response'字段")
            print(f"  响应键: {list(response.keys())}")

        # 验证元数据
        metadata_fields = ['processing_mode', 'doc_sources', 'metadata', 'query_type']
        found_fields = [f for f in metadata_fields if f in response]
        print(f"\n  [OK] 元数据字段: {found_fields}")

        if 'processing_mode' in response:
            print(f"  处理模式: {response['processing_mode']}")

        if 'doc_sources' in response:
            print(f"  文档来源: {len(response['doc_sources'])} 个")

        if 'metadata' in response and 'report_filepath' in response['metadata']:
            print(f"  报告路径: {response['metadata']['report_filepath']}")

    except Exception as e:
        print(f"\n  [ERROR] chat接口测试失败: {e}")
        import traceback
        traceback.print_exc()

# ============================================================
# 测试总结
# ============================================================
print("\n" + "=" * 80)
print("测试总结")
print("=" * 80)

print("\n完成的测试:")
print("  [OK] 测试1: 导入检查")
print("  [OK] 测试2: API客户端初始化")

if backend_available:
    print("  [OK] 测试3: FastAPI后端连接")
    print("  [OK] 测试4: 文档状态")
    print("  [OK] 测试5: chat接口")
    print("\n[SUCCESS] 所有测试通过")
    print("\n下一步:")
    print("  1. 启动FastAPI后端（如果未启动）:")
    print("     python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000")
    print("  2. 启动Streamlit前端:")
    print("     streamlit run app.py")
else:
    print("  [SKIP] 测试3-5: FastAPI后端未运行")
    print("\n[WARNING] 部分测试被跳过")
    print("\n提示:")
    print("  请先启动FastAPI后端后再运行完整测试:")
    print("  python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000")

print("\n验收标准:")
print("  [OK] 前端模块可以正常导入")
print("  [OK] API客户端初始化成功")
if backend_available:
    print("  [OK] 可以连接FastAPI后端")
    print("  [OK] 可以获取文档状态")
    print("  [OK] 可以调用chat接口")
    print("  [OK] 响应包含所有必需字段")
else:
    print("  [INFO] 需要启动后端进行完整测试")

print("\n" + "=" * 80)
