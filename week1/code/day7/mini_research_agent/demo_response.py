
from app.models.paper import Paper
from app.models.request import SearchRequest
from app.models.response import SearchResponse


# 1. 创建检索请求
request = SearchRequest(
    query="Spatial Reasoning",
    top_k=5,
    sort_by="submittedDate"
)


# 2. 模拟检索得到的两篇论文
paper1 = Paper.model_validate({
    "paper_id": "demo-001",
    "title": "Spatial Reasoning in MLLMs",
    "authors": ["Author A"],
    "abstract": "A study of spatial reasoning.",
    "published": "2026-11-01T10:00:00Z",
    "url": "https://example.com/papers/demo-001"
})

paper2 = Paper.model_validate({
    "paper_id": "demo-002",
    "title": "Geometry-aware Language Models",
    "authors": ["Author B"],
    "abstract": "A study of geometric representations.",
    "published": "2026-11-02T10:00:00Z",
    "url": "https://example.com/papers/demo-002"
})


# 3. 创建完整响应对象
response = SearchResponse(
    request=request,
    papers=[paper1, paper2],
    elapsed_seconds=1.25
)


# 4. 访问嵌套字段
print("检索关键词：", response.request.query)
print("要求返回数量：", response.request.top_k)
print("实际返回数量：", response.count)
print("检索耗时：", response.elapsed_seconds)

for paper in response.papers:
    print("论文标题：", paper.title)


# 5. 转换为 JSON 字符串
print("\n完整 JSON 响应：")
print(response.model_dump_json(indent=4))


# 6. 验证计算属性
response.papers.pop()

print("\n删除一篇论文后：")
print("实际返回数量：", response.count)
