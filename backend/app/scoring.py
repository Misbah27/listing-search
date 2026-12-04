from dataclasses import dataclass
from datetime import date

from app.models import Listing

# Tuning knobs, kept in one place so changing a weight is a one-line edit.
BUDGET_WEIGHT = 0.7
RECENCY_WEIGHT = 0.3
RECENCY_HALF_LIFE_DAYS = 30
OVER_BUDGET_PENALTY = 2.0  # 10% over budget -> fit 0.8
UNDER_BUDGET_PENALTY = 1.0  # 10% under budget -> fit 0.9


def budget_fit(price: float, target_budget: float) -> float:
    """1.0 at the target, falling linearly with % distance;
    over budget falls twice as fast."""
    diff = (price - target_budget) / target_budget
    penalty = OVER_BUDGET_PENALTY if diff > 0 else UNDER_BUDGET_PENALTY
    return max(0.0, 1.0 - abs(diff) * penalty)


def recency(listed_date: date, as_of: date) -> float:
    """1.0 when listed today, halving every RECENCY_HALF_LIFE_DAYS days."""
    days_old = max(0, (as_of - listed_date).days)
    return 0.5 ** (days_old / RECENCY_HALF_LIFE_DAYS)


def relevance(listing: Listing, target_budget: float | None, as_of: date) -> float:
    """Relevance score from 0 to 100, rounded to 2 decimals."""
    fresh = recency(listing.listed_date, as_of)
    if target_budget is None:
        raw = fresh
    else:
        raw = (
            BUDGET_WEIGHT * budget_fit(listing.price, target_budget)
            + RECENCY_WEIGHT * fresh
        )
    return round(raw * 100, 2)


@dataclass(frozen=True)
class ScoredListing:
    listing: Listing
    score: float


def _sort_key(item: ScoredListing) -> tuple:
    listing = item.listing
    return (
        -item.score,  # 1. highest score first
        -listing.listed_date.toordinal(),  # 2. then newest first
        listing.price,  # 3. then cheapest first
        listing.source,  # 4. then fixed identity order,
        listing.id,  #    so ties always come out the same
    )


def rank_listings(
    listings: list[Listing], target_budget: float | None, as_of: date
) -> list[ScoredListing]:
    scored = [
        ScoredListing(listing, relevance(listing, target_budget, as_of))
        for listing in listings
    ]
    return sorted(scored, key=_sort_key)
