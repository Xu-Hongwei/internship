from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    computed_field,
)

from app.models.paper import Paper
from app.models.request import SearchRequest

class SearchResponse(BaseModel):

    model_config = ConfigDict(extra="forbid")

    request: SearchRequest

    papers: list[Paper] = Field(default_factory=list)

    elapsed_seconds: float = Field(
        default=0.0,
        ge=0,
        description="检索耗时（秒）"
    )

    source: Literal["arxiv"] = "arxiv"

    # 自动计算返回的论文数量
    @computed_field
    @property
    def count(self) -> int:
        return len(self.papers)    