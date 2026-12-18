from app.models.request import SearchRequest
from pydantic import ValidationError


# 测试正常输入
try:
    request = SearchRequest(
        query="   Spatial     Reasoning   ",
        top_k="5",
        start_date="2026-01-01",
        end_date="2026-12-31"
    )

    print("校验成功：")
    print(request.model_dump_json(indent=4))

except ValidationError as e:
    print(e)


# 测试非法日期范围
try:
    request = SearchRequest(
        query="Transformer",
        start_date="2026-12-31",
        end_date="2026-01-01"
    )

except ValidationError as e:
    print("\n校验失败：")


    print(request.model_dump_json(indent=4))

    for error in e.errors():
        print("错误位置：", error["loc"])
        print("错误原因：", error["msg"])
