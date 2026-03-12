"""测试 Jinja2 渲染"""
from jinja2 import Template
import yaml
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
yaml_file = project_root / "prompt" / "templates" / "rag_retrieval.yaml"

with open(yaml_file, 'r', encoding='utf-8') as f:
    data = yaml.safe_load(f)
    template_str = data['template']

print("原始模板包含占位符:")
print(f"  {{'{{query}}' in template}}: {'{'+'{'+'query'+'}'+'}' in template_str}")
print(f"  {{'{{retrieved_docs}}' in template}}: {'{'+'{'+'retrieved_docs'+'}'+'}' in template_str}")
print()

# 创建 Jinja2 模板
template = Template(template_str)

# 渲染
rendered = template.render(query="测试问题", retrieved_docs="测试文档")

print("渲染后包含占位符:")
print(f"  {{'{{query}}' in rendered}}: {'{'+'{'+'query'+'}'+'}' in rendered}")
print(f"  {{'{{retrieved_docs}}' in rendered}}: {'{'+'{'+'retrieved_docs'+'}'+'}' in rendered}")
print()

if "测试问题" in rendered:
    print("✅ 渲染成功，测试数据已插入")
else:
    print("❌ 渲染可能有问题")

print()
print("渲染后前300字符:")
print(rendered[:300])
