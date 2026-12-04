from datetime import date, timedelta

import pytest

from app.repository import load_listings
from app.scoring import budget_fit, rank_listings, recency, relevance
from tests.helpers import make_listing

AS_OF = date(2026, 9, 1)


# --- budget fit ---

@pytest.mark.parametrize(
    "price, expected",
    [
        (500000, 1.0),  # exact match
        (450000, 0.9),  # 10% under
        (550000, 0.8),  # 10% over, penalized 2x
        (250000, 0.5),  # 50% under
        (800000, 0.0),  # 60% over -> floored at 0
    ],
)
def test_budget_fit(price, expected):
    assert budget_fit(price, 500000) == pytest.approx(expected)


# --- recency ---

@pytest.mark.parametrize(
    "days_old, expected",
    [
        (0, 1.0),
        (30, 0.5),
        (60, 0.25),
        (-5, 1.0),  # listed in the "future" (bad feed data) -> treated as today
    ],
)
def test_recency_halves_every_30_days(days_old, expected):
    listed = AS_OF - timedelta(days=days_old)
    assert recency(listed, AS_OF) == pytest.approx(expected)


# --- combined relevance ---

def test_perfect_match_listed_today_scores_100():
    listing = make_listing(price=500000, listed_date=AS_OF)
    assert relevance(listing, 500000, AS_OF) == 100.0


def test_relevance_blends_budget_and_recency():
    listing = make_listing(price=500000, listed_date=AS_OF - timedelta(days=30))
    assert relevance(listing, 500000, AS_OF) == 85.0  # 0.7 * 1.0 + 0.3 * 0.5


def test_without_target_budget_score_is_recency_only():
    listing = make_listing(price=999999, listed_date=AS_OF - timedelta(days=30))
    assert relevance(listing, None, AS_OF) == 50.0


# --- ranking and tie-breaks ---

def test_higher_score_ranks_first():
    close = make_listing(id="close", price=500000)
    far = make_listing(id="far", price=700000)
    ranked = rank_listings([far, close], 500000, AS_OF)
    assert [r.listing.id for r in ranked] == ["close", "far"]


def test_tied_scores_break_by_newer_first():
    older = make_listing(id="older", price=800000, listed_date=date(2020, 1, 1))
    newer = make_listing(id="newer", price=800000, listed_date=date(2020, 1, 2))
    ranked = rank_listings([older, newer], 500000, AS_OF)
    assert [r.score for r in ranked] == [0.0, 0.0]
    assert [r.listing.id for r in ranked] == ["newer", "older"]


def test_tied_score_and_date_break_by_lower_price():
    under = make_listing(id="under", price=450000)  # 10% under -> fit 0.9
    over = make_listing(id="over", price=525000)    # 5% over x2 -> fit 0.9
    ranked = rank_listings([over, under], 500000, AS_OF)
    assert ranked[0].score == ranked[1].score
    assert [r.listing.id for r in ranked] == ["under", "over"]


def test_full_tie_is_deterministic_regardless_of_input_order():
    a = make_listing(id="A1", source="MLS_A")
    b = make_listing(id="A1", source="MLS_B")
    forward = [r.listing.key for r in rank_listings([a, b], 500000, AS_OF)]
    backward = [r.listing.key for r in rank_listings([b, a], 500000, AS_OF)]
    assert forward == backward == [("MLS_A", "A1"), ("MLS_B", "A1")]


def test_empty_input_returns_empty():
    assert rank_listings([], 500000, AS_OF) == []


# --- against the real sample data ---

def test_sample_best_match_for_450k_budget():
    ranked = rank_listings(load_listings(), 450000, date(2026, 9, 5))
    assert len(ranked) == 12
    assert ranked[0].listing.key == ("MLS_A", "A1")