import math
from dataclasses import dataclass, field
from datetime import date

from app.errors import InvalidQueryError
from app.filters import Filters, apply_filters
from app.models import Listing
from app.scoring import ScoredListing, rank_listings

DEFAULT_PAGE_SIZE = 10
MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class SearchQuery:
    filters: Filters = field(default_factory=Filters)
    target_budget: float | None = None
    page: int = 1
    page_size: int = DEFAULT_PAGE_SIZE

    def __post_init__(self) -> None:
        if self.target_budget is not None and self.target_budget <= 0:
            raise InvalidQueryError(
                "INVALID_VALUE", "targetBudget", "targetBudget must be greater than 0"
            )
        if self.page < 1:
            raise InvalidQueryError(
                "INVALID_VALUE", "page", "page must be 1 or greater"
                )
        if not 1 <= self.page_size <= MAX_PAGE_SIZE:
            raise InvalidQueryError(
                "INVALID_PAGE_SIZE",
                "pageSize",
                f"pageSize must be between 1 and {MAX_PAGE_SIZE}",
            )


@dataclass(frozen=True)
class SearchResult:
    items: list[ScoredListing]
    total: int
    page: int
    page_size: int
    total_pages: int


def search(listings: list[Listing], query: SearchQuery, as_of: date) -> SearchResult:
    """Filter, then rank, then paginate"""
    matched = apply_filters(listings, query.filters)
    ranked = rank_listings(matched, query.target_budget, as_of)

    total = len(ranked)
    start = (query.page - 1) * query.page_size
    return SearchResult(
        items=ranked[start : start + query.page_size],
        total=total,
        page=query.page,
        page_size=query.page_size,
        total_pages=math.ceil(total / query.page_size),
    )