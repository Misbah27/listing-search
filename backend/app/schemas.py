from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from app.models import Listing
from app.search import SearchResult


class ApiModel(BaseModel):
    """Base for response models: snake_case in Python, camelCase in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class SearchItem(ApiModel):
    listing: Listing
    score: float


class SearchResponse(ApiModel):
    items: list[SearchItem]
    total: int
    page: int
    page_size: int
    total_pages: int

    @classmethod
    def from_result(cls, result: SearchResult) -> "SearchResponse":
        return cls(
            items=[SearchItem(listing=i.listing, score=i.score) for i in result.items],
            total=result.total,
            page=result.page,
            page_size=result.page_size,
            total_pages=result.total_pages,
        )