from re import match
import json
from datetime import date

import pytest

from app.models import Listing, Status
from app.repository import DataLoadError, load_listings

VALID = {
    "id": "A1",
    "source": "MLS_A",
    "address": "123 Main St",
    "city": "Springfield",
    "state": "VA",
    "zip": "22150",
    "price": 450000,
    "bedrooms": 2,
    "bathrooms": 1.5,
    "sqft": 980,
    "latitude": 38.7893,
    "longitude": -77.1873,
    "listedDate": "2026-08-29",
    "status": "active",
    "description": "Bright condo.",
}


def write_json(tmp_path, data):
    path = tmp_path / "listings.json"
    path.write_text(json.dumps(data))
    return path


# happy path

def test_load_sample_file():
    listings = load_listings()
    assert len(listings) == 12
    assert all(isinstance(item, Listing) for item in listings)

def test_parses_types_and_aliases(tmp_path):
    [listing] = load_listings(write_json(tmp_path, [VALID]))
    assert listing.listed_date == date(2026, 8, 29)
    assert listing.status is Status.ACTIVE
    assert listing.key == ("MLS_A", "A1")

def test_listing_is_immutable(tmp_path):
    [listing] = load_listings(write_json(tmp_path, [VALID]))
    with pytest.raises(Exception):
        listing.price = 1

# file level failures

def test_missing_file_raises(tmp_path):
    with pytest.raises(DataLoadError, match="not found"):
        load_listings(tmp_path / "nope.json")

def test_malformed_json_raises(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{not json")
    with pytest.raises(DataLoadError, match="Ivalid JSON"):
        load_listings(path)

def test_top_level_not_array_raises(tmp_path):
    with pytest.raises(DataLoadError, match="array"):
        load_listings(write_json(tmp_path, {"listings":[]}))


# record level failures

def test_negative_price_is_skipped_and_logged(tmp_path, caplog):
    bad = {**VALID, "id":"A2", "price":-5}
    listings = load_listings(write_json(tmp_path, [VALID, bad]))
    assert [item.id for item in listings] == ["A1"]
    assert "Skipping invalid record at index 1" in caplog.text


def test_unknown_status_is_skipped(tmp_path):
    bad = {**VALID, "id": "A2", "status": "actve"}
    listings = load_listings(write_json(tmp_path, [VALID, bad]))
    assert [item.id for item in listings] == ["A1"]

def test_empty_array_returns_empty_list(tmp_path):
    assert load_listings(write_json(tmp_path, [])) == []


# Identity level failures

def test_same_id_different_source_both_kept(tmp_path):
    other = {**VALID, "source":"MLS_B"}
    listings = load_listings(write_json(tmp_path, [VALID, other]))
    assert {item.key for item in listings} == {("MLS_A", "A1"), ("MLS_B", "A1")}


def test_duplicate_source_and_id_keeps_first(tmp_path, caplog):
    second = {**VALID, "price": 999999}
    listings = load_listings(write_json(tmp_path, [VALID, second]))
    assert len(listings) == 1
    assert listings[0].price == 450000
    assert "duplicate key" in caplog.text


