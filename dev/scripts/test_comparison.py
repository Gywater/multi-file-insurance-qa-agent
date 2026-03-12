"""
测试对比功能修复

验证产品识别和数据结构是否正确
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

print("=" * 70)
print("测试对比功能修复")
print("=" * 70)
print()

from agents.deliberative_agent import DeliberativeAgent
from config.settings import get_settings
from agents.langchain_integration import create_llm

# 创建 LLM 和 DeliberativeAgent
print("1. 初始化组件...")
try:
    settings = get_settings()
    llm = create_llm()
    agent = DeliberativeAgent(llm=llm)
    print("   ✅ 组件初始化成功")
except Exception as e:
    print(f"   ❌ 初始化失败: {e}")
    sys.exit(1)

print()

# 测试产品识别
print("2. 测试产品识别:")
test_queries = [
    "重疾险和医疗险有什么区别？",
    "雇主责任险和团体意外险对比",
    "寿险和年金险哪个好？"
]

for query in test_queries:
    products = agent._extract_products_for_comparison(query)
    print(f"   问题: {query}")
    print(f"   识别的产品: {products}")
    if products:
        print(f"   ✅ 成功识别 {len(products)} 个产品")
    else:
        print(f"   ⚠️  未识别到产品（将使用信息查询方式）")
    print()

print()

# 测试数据结构
print("3. 测试数据结构提取:")
print("   测试产品: 重疾险")

try:
    # 模拟检索文档
    sample_docs = """文档1: 重疾险是指重大疾病保险，当被保险人发生合同约定的重大疾病时，保险公司按约定给付保险金。
保障范围：包括恶性肿瘤、急性心肌梗死、脑中风后遗症等重大疾病。
保费：根据年龄和性别确定，通常每年几千到几万元。
特色：确诊即赔付，不需要报销，可用于支付医疗费用或弥补收入损失。"""

    extracted = agent._extract_product_info("重疾险", sample_docs)
    print(f"   提取的结果:")
    print(f"   - coverage: {extracted.get('coverage', 'N/A')[:80]}...")
    print(f"   - price: {extracted.get('price', 'N/A')[:80]}...")
    print(f"   - feature: {extracted.get('feature', 'N/A')[:80]}...")

    # 验证数据结构
    required_keys = ["coverage", "price", "feature"]
    has_all_keys = all(key in extracted for key in required_keys)
    if has_all_keys:
        print(f"   ✅ 数据结构正确，包含所有必需字段")
    else:
        print(f"   ❌ 数据结构不完整，缺少字段: {[k for k in required_keys if k not in extracted]}")

except Exception as e:
    print(f"   ❌ 提取失败: {e}")

print()

# 测试报告生成
print("4. 测试报告生成:")
try:
    from agents.tools.report_tool import ReportTool

    report_tool = ReportTool(llm=llm)

    # 构造测试数据
    test_products = [
        {
            "name": "测试产品A",
            "coverage": "覆盖意外伤害",
            "price": "每年1000元",
            "feature": "快速理赔"
        },
        {
            "name": "测试产品B",
            "coverage": "覆盖疾病医疗",
            "price": "每年2000元",
            "feature": "保障全面"
        }
    ]

    report = report_tool._generate_product_comparison({"products": test_products})
    print(f"   生成的报告:")
    print("   " + "\n   ".join(report.split("\n")[:15]))

    # 检查报告是否包含内容
    if "测试产品A" in report and "测试产品B" in report:
        if "覆盖意外伤害" in report and "快速理赔" in report:
            print(f"   ✅ 报告生成成功，数据正确填充")
        else:
            print(f"   ⚠️  报告生成成功，但数据可能不完整")
    else:
        print(f"   ❌ 报告生成失败")

except Exception as e:
    print(f"   ❌ 报告生成失败: {e}")

print()
print("=" * 70)
print("测试完成")
print("=" * 70)
print()
print("总结:")
print("  1. 产品识别: 测试重疾险、医疗险、寿险等")
print("  2. 数据结构: 测试 coverage/price/feature 提取")
print("  3. 报告生成: 测试表格数据是否正确填充")
print()
print("下一步:")
print("  1. 重启应用 (run.bat)")
print("  2. 测试问题: '重疾险和医疗险有什么区别？'")
print("  3. 验证:")
print("     - 用户消息立即显示")
print("     - 显示'正在思考中...'")
print("     - 停止按钮可见")
print("     - 回答内容不是空白")
print("=" * 70)
