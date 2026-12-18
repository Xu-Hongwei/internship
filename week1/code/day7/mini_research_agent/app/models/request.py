from datetime import date
from typing import Literal,Self

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator,
    model_validator
)

class   SearchRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    query: str = Field(
        min_length=1,
        max_length=500,
        description="论文检索关键词"
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=50,
        description="返回论文数量"
    )

    sort_by: Literal[
        "relevance",
        "submittedDate",
        "lastUpdatedDate"
    ] = "relevance"

    sort_order: Literal[
        "ascending",
        "descending"
    ] = "descending"

    start_date: date | None = None
    end_date: date | None = None


    # 单字段校验：规范化检索关键词
    @field_validator("query", mode="before")
    @classmethod
    def normalize_query(cls, value):
        if isinstance(value, str):
            return " ".join(value.split())

        return value

    # 多字段校验：检查时间范围
    @model_validator(mode="after")
    def validate_date_range(self) -> Self:
        if self.start_date is not None and self.end_date is not None:
            if self.start_date > self.end_date:
                raise ValueError("起始日期不能晚于结束日期")

        return self