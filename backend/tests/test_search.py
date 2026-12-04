from datetime import date

import pytest

from app.errors import InvalidQueryError
from app.filters import Filters
from app.repository import load_listings
from app.search import MAX_PAGE_SIZE, SearchQuery, search
from tests.helpers import make_listing

AS_OF = date(2026, 9, 5)


@pytest.fixture(scope="module")
def listings():
    return load_listings()


# --- query validation ---

@pytest.mark.parametrize(
    "kwargs, code, field",
    [
        ({"target_budget": 0}, "INVALID_VALUE", "targetBudget"),
        ({"target_budget": -1}, "INVALID_VALUE", "targetBudget"),
        ({"page": 0}, "INVALID_VALUE", "page"),
        ({"page_size": 0}, "INVALID_PAGE_SIZE", "pageSize"),
        ({"page_size": -5}, "INVALID_PAGE_SIZE", "pageSize"),
        ({"page_size": MAX_PAGE_SIZE + 1}, "INVALID_PAGE_SIZE", "pageSize"),
    ],
)
def test_invalid_query_params_raise(kwargs, code, field):
    with pytest.raises(InvalidQueryError) as exc:
        SearchQuery(**kwargs)
    assert exc.value.code == code
    assert exc.value.field == field


def test_max_page_size_is_allowed():
    SearchQuery(page_size=MAX_PAGE_SIZE)


# --- pagination ---

def test_defaults_return_first_page_of_ten(listings):
    result = search(listings, SearchQuery(), AS_OF)
    assert len(result.items) == 10
    assert (result.total, result.page, result.page_size, result.total_pages) == (12, 1, 10, 2)


def test_last_page_is_partial(listings):
    result = search(listings, SearchQuery(page=3, page_size=5), AS_OF)
    assert len(result.items) == 2
    assert result.total_pages == 3


def test_page_beyond_last_returns_empty_with_totals(listings):
    result = search(listings, SearchQuery(page=4, page_size=5), AS_OF)
    assert result.items == []
    assert result.total == 12
    assert result.total_pages == 3


def test_pages_cover_all_results_without_overlap(listings):
    seen = []
    for page in (1, 2, 3):
        query = SearchQuery(target_budget=500000, page=page, page_size=5)
        seen.extend(item.listing.key for item in search(listings, query, AS_OF).items)
    assert len(seen) == 12
    assert len(set(seen)) == 12


def test_exact_multiple_of_page_size():
    ten = [make_listing(id=str(i)) for i in range(10)]
    assert search(ten, SearchQuery(page=2, page_size=5), AS_OF).total_pages == 2
    assert search(ten, SearchQuery(page=3, page_size=5), AS_OF).items == []


def test_no_matches_returns_empty_result(listings):
    query = SearchQuery(filters=Filters(city="Atlantis"))
    result = search(listings, query, AS_OF)
    assert (result.items, result.total, result.total_pages) == ([], 0, 0)


# --- pipeline order ---

def test_filters_and_ranking_run_before_pagination(listings):
    query = SearchQuery(
        filters=Filters(city="springfield"), target_budget=450000, page_size=2
    )
    result = search(listings, query, AS_OF)
    assert result.total == 4
    assert result.total_pages == 2
    assert [item.listing.key for item in result.items] == [
        ("MLS_A", "A1"),
        ("MLS_B", "B7"),
    ]