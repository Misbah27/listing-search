from datetime import date

from app.models import Listing

_BASE = dict(
    id="X1",
    source="MLS_A",
    address="1 Test St",
    city="Springfield",
    state="VA",
    zip="22150",
    price=500000,
    bedrooms=3,
    bathrooms=2.0,
    sqft=1500,
    latitude=38.8,
    longitude=-77.2,
    listed_date=date(2026, 9, 1),
    status="active",
    description="Nice home.",
)


def make_listing(**overrides) -> Listing:
    """Build a valid lisitng, changing only the fields test cares about"""
    return Listing(**{**_BASE, **overrides})
