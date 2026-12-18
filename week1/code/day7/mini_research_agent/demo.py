
from app.models.paper import Paper


# 模拟从外部 API 获取的数据
paper_data = {
    "paper_id": "demo-001",
    "title": "Spatial Reasoning in Multimodal Models",
    "authors": ["Author A", "Author B"],
    "abstract": "This paper studies spatial reasoning.",
    "published": "2026-11-01T10:00:00Z",
    "url": "https://example.com/papers/demo-001"
}


# 将字典转换为 Paper 对象
paper = Paper.model_validate(paper_data)


# 查看论文信息
print("论文标题：", paper.title)
print("论文作者：", paper.authors)
print("发表时间：", paper.published)
print("论文链接：", paper.url)


# 查看类型转换结果
print("\n数据类型：")
print(type(paper))
print(type(paper.published))
print(type(paper.url))


print("\nPython 字典：")
print(paper.model_dump())

# 转换为 JSON 兼容的字典
print("\nJSON 兼容字典：")
print(paper.model_dump(mode="json"))

# 转换为 JSON 字符串
print("\nJSON 字符串：")
print(paper.model_dump_json(indent=4))

from pydantic import ValidationError

# 复制原始字典，构造错误数据
invalid_data = paper_data.copy()

invalid_data["authors"] = []
invalid_data["url"] = "hello"

try:
    paper = Paper.model_validate(invalid_data)

except ValidationError as e:
    for error in e.errors():
        print("错误位置：", error["loc"])
        print("错误原因：", error["msg"])