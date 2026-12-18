from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl, ConfigDict

class Paper(BaseModel):

    # 禁止使用额外的字段，自动去除首尾空格；定义的是整个 Paper 模型的行为，而不是某个具体字段的行为。
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    paper_id: str = Field(min_length=1, description="唯一论文标识")

    title: str = Field(min_length=1, description="论文标题")

    authors: list[str] = Field(min_length=1, description="论文作者表")

    abstract: str = Field(min_length=1, description="论文摘要")

    published: datetime = Field(description="论文发布时间")

    url: HttpUrl = Field(description="论文访问网址")