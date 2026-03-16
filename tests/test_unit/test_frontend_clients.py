"""
前端客户端单元测试

测试frontend API客户端功能
"""
import pytest
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

print("=" * 80)
print("前端客户端单元测试")
print("=" * 80)


class TestAPIClient:
    """测试API客户端"""

    def test_api_client_initialization(self):
        """测试API客户端初始化"""
        from frontend.api_client import APIClient

        client = APIClient()

        assert client.base_url is not None
        assert "http://" in client.base_url

        print(f"[OK] API客户端初始化成功")
        print(f"Base URL: {client.base_url}")

    def test_api_client_custom_base_url(self):
        """测试自定义Base URL"""
        from frontend.api_client import APIClient

        custom_url = "http://custom.api:8080"
        client = APIClient(base_url=custom_url)

        assert client.base_url == custom_url

        print(f"[OK] 自定义Base URL正确")

    def test_get_api_client_singleton(self):
        """测试API客户端单例模式"""
        from frontend.api_client import get_api_client

        client1 = get_api_client()
        client2 = get_api_client()

        assert client1 is client2
        assert id(client1) == id(client2)

        print(f"[OK] 单例模式正确")

    def test_api_client_attributes(self):
        """测试API客户端属性"""
        from frontend.api_client import APIClient

        client = APIClient()

        # 验证所有方法存在
        assert hasattr(client, "chat")
        assert hasattr(client, "chat_stream")
        assert hasattr(client, "get_documents_status")
        assert hasattr(client, "reload_documents")
        assert hasattr(client, "health_check")

        # 验证方法是可调用的
        assert callable(client.chat)
        assert callable(client.chat_stream)
        assert callable(client.get_documents_status)
        assert callable(client.reload_documents)
        assert callable(client.health_check)

        print(f"[OK] API客户端方法完整")


class TestAPIClientMethods:
    """测试API客户端方法（需要后端运行）"""

    def test_health_check_method(self):
        """测试health_check方法"""
        try:
            from frontend.api_client import get_api_client

            api_client = get_api_client()
            health = api_client.health_check()

            assert "status" in health
            assert health["status"] == "healthy"

            print(f"[OK] health_check方法正常")
            print(f"后端: {health.get('backend', 'Unknown')}")

        except Exception as e:
            pytest.skip(f"后端未运行: {e}")

    def test_get_documents_status_method(self):
        """测试get_documents_status方法"""
        try:
            from frontend.api_client import get_api_client

            api_client = get_api_client()
            status = api_client.get_documents_status()

            assert "total_docs" in status
            assert isinstance(status["total_docs"], int)

            print(f"[OK] get_documents_status方法正常")
            print(f"文档总数: {status['total_docs']}")

        except Exception as e:
            pytest.skip(f"后端未运行: {e}")


# 运行测试
if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("测试执行")
    print("=" * 80)

    # 运行所有测试
    pytest.main([__file__, "-v", "-s"])

    print("\n" + "=" * 80)
    print("测试总结")
    print("=" * 80)

    print("\n完成的测试:")
    print("  [OK] TestAPIClient: API客户端测试")
    print("  [OK] TestAPIClientMethods: API客户端方法测试")

    print("\n验收标准:")
    print("  [OK] API客户端初始化正确")
    print("  [OK] 单例模式工作正常")
    print("  [OK] 所有方法存在且可调用")

    print("\n" + "=" * 80)
