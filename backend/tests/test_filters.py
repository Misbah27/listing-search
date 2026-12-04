import pytest

from app.errors import InvalidQueryError
from app.filters import Filters, apply_filters
from app.repository import load_listings
from tests.helpers import make_listing

#  validation


@pytest.mark.parametrize(
    "kwargs, code, field",
    [
        ({"min_price": -1}, "INVALID_VALUE", "minPrice"),
        ({"max_price": -1}, "INVALID_VALUE", "maxPrice"),
        ({"min_price": 600000, "max_price": 500000}, "INVALID_PRICE_RANGE", "minPrice"),
        ({"min_bedrooms": -1}, "INVALID_VALUE", "minBedrooms"),
        ({"keyword": "!!!"}, "INVALID_KEYWORD", "keyword"),
    ],
)
def test_invalid_filters_raise(kwargs, code, field):
    with pytest.raises(InvalidQueryError) as exc:
        Filters(**kwargs)
    assert exc.value.code == code
    assert exc.value.field == field


def test_equal_min_and_max_price_is_valid():
    Filters(min_price=500000, max_price=500000)


def test_blank_city_means_no_city_filter():
    assert Filters(city="   ").city_key is None


# matching


def test_no_filters_returns_everything():
    listings = [make_listing(id="1"), make_listing(id="2")]
    assert apply_filters(listings, Filters()) == listings


def test_price_bounds_are_inclusive():
    listings = [
        make_listing(id=str(p), price=p) for p in (399999, 400000, 500000, 500001)
    ]
    result = apply_filters(listings, Filters(min_price=400000, max_price=500000))
    assert [item.price for item in result] == [400000, 500000]


def test_min_bedrooms():
    listings = [make_listing(id="2", bedrooms=2), make_listing(id="3", bedrooms=3)]
    result = apply_filters(listings, Filters(min_bedrooms=3))
    assert [item.id for item in result] == ["3"]


def test_city_match_ignores_case_and_whitespace():
    listings = [make_listing(city="Springfield "), make_listing(id="2", city="Reston")]
    result = apply_filters(listings, Filters(city="  SPRINGFIELD"))
    assert [item.city for item in result] == ["Springfield "]


def test_city_with_no_matches_returns_empty_not_error():
    assert apply_filters([make_listing()], Filters(city="Atlantis")) == []


def test_keyword_matches_whole_words_only():
    listing = make_listing(description="New carpet throughout.")
    assert apply_filters([listing], Filters(keyword="pet")) == []


def test_keyword_terms_are_anded():
    listing = make_listing(description="Fenced yard, updated kitchen.")
    assert apply_filters([listing], Filters(keyword="fenced kitchen")) == [listing]
    assert apply_filters([listing], Filters(keyword="fenced pool")) == []


def test_keyword_ignores_case_and_punctuation():
    listing = make_listing(description="Walkable to Metro.")
    assert apply_filters([listing], Filters(keyword="METRO!")) == [listing]


def test_filters_combine():
    a = make_listing(id="a", city="Reston", price=600000, bedrooms=4)
    b = make_listing(id="b", city="Reston", price=600000, bedrooms=2)
    c = make_listing(id="c", city="Vienna", price=600000, bedrooms=4)
    result = apply_filters([a, b, c], Filters(city="reston", min_bedrooms=3))
    assert result == [a]


#  against the real sample data


def test_sample_springfield_has_four_listings():
    result = apply_filters(load_listings(), Filters(city="springfield"))
    assert {item.key for item in result} == {
        ("MLS_A", "A1"),
        ("MLS_B", "B7"),
        ("MLS_A", "A2"),
        ("MLS_B", "B8"),
    }
