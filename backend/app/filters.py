from dataclasses import dataclass

from app.errors import InvalidQueryError
from app.models import Listing
from app.normalize import normalize_text, tokenize


@dataclass(frozen=True)
class Filters:
    min_price: float | None = None
    max_price: float | None = None
    min_bedrooms: int | None = None
    city: str | None = None
    keyword: str | None = None

    def __post_init__(self) -> None:
        if self.min_price is not None and self.min_price < 0:
            raise InvalidQueryError(
                "INVALID_VALUE", "minPrice", "minPrice must be 0 or greater"
            )
        if self.max_price is not None and self.max_price < 0:
            raise InvalidQueryError(
                "INVALID_VALUE", "maxPrice", "maxPrice must be 0 or greater"
            )
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise InvalidQueryError(
                "INVALID_PRICE_RANGE",
                "minPrice",
                f"minPrice ({self.min_price:g}) cannot be greater than "
                f"maxPrice ({self.max_price:g})",
            )
        if self.min_bedrooms is not None and self.min_bedrooms < 0:
            raise InvalidQueryError(
                "INVALID_VALUE", "minBedrooms", "minBedrooms must be 0 or greater"
            )
        if self.keyword and self.keyword.strip() and not self.keyword_terms:
            raise InvalidQueryError(
                "INVALID_KEYWORD",
                "keyword",
                "keyword must contain at least one letter or number",
            )

    @property
    def city_key(self) -> str | None:
        """Normalized city, or None if not provided or blank."""
        if self.city is None:
            return None
        return normalize_text(self.city) or None

    @property
    def keyword_terms(self) -> frozenset[str]:
        return tokenize(self.keyword) if self.keyword else frozenset()


def matches(listing: Listing, filters: Filters) -> bool:
    if filters.min_price is not None and listing.price < filters.min_price:
        return False
    if filters.max_price is not None and listing.price > filters.max_price:
        return False
    if filters.min_bedrooms is not None and listing.bedrooms < filters.min_bedrooms:
        return False
    if (
        filters.city_key is not None
        and normalize_text(listing.city) != filters.city_key
    ):
        return False
    if filters.keyword_terms and not filters.keyword_terms <= tokenize(
        listing.description
    ):
        return False
    return True


def apply_filters(listings: list[Listing], filters: Filters) -> list[Listing]:
    return [listing for listing in listings if matches(listing, filters)]
