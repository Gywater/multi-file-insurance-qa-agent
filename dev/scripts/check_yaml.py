"""检查 YAML 解析"""
import yaml
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
yaml_file = project_root / "prompt" / "templates" / "rag_retrieval.yaml"

print(f"检查文件: {yaml_file}")
print(f"文件存在: {yaml_file.exists()}")
print()

with open(yaml_file, 'r', encoding='utf-8') as f:
    content = f.read()
    print(f"原始文件大小: {len(content)} 字符")
    print()

data = yaml.safe_load(content)
print(f"YAML 解析后的键: {list(data.keys())}")
print()

if 'template' in data:
    template = data['template']
    print(f"Template 类型: {type(template)}")
    print(f"Template 长度: {len(template)} 字符")
    print()
    print("Template 前 200 字符:")
    print(template[:200])
    print()
    print("Template 后 200 字符:")
    print(template[-200:])
else:
    print("❌ 'template' 键不存在！")
    print(f"可用的键: {list(data.keys())}")
