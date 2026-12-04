from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.api import app, get_as_of

URL = "/api/listings/search"


@pytest.fixture
def client():
    app.dependency_overrides[get_as_of] = lambda: date(2026, 9, 5)
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


# happy path 

def test_search_returns_ranked_page(client):
    response = client.get(
        URL, params={"city": "Springfield", "targetBudget": 450000, "pageSize": 2}
    )
    assert response.status_code == 200
    body = response.json()
    assert (body["total"], body["page"], body["pageSize"], body["totalPages"]) == (4, 1, 2, 2)
    top = body["items"][0]
    assert top["listing"]["id"] == "A1"
    assert top["listing"]["source"] == "MLS_A"
    assert top["listing"]["listedDate"] == "2026-08-29"
    assert isinstance(top["score"], float)


def test_no_params_returns_first_page_of_all(client):
    body = client.get(URL).json()
    assert body["total"] == 12
    assert len(body["items"]) == 10


def test_response_keys_are_camel_case(client):
    body = client.get(URL).json()
    assert set(body) == {"items", "total", "page", "pageSize", "totalPages"}


# valid queries with empty results 

def test_city_with_no_matches_returns_200_empty(client):
    response = client.get(URL, params={"city": "Atlantis"})
    assert response.status_code == 200
    body = response.json()
    assert (body["items"], body["total"], body["totalPages"]) == ([], 0, 0)


def test_page_beyond_last_returns_200_empty(client):
    body = client.get(URL, params={"page": 99}).json()
    assert body["items"] == []
    assert body["total"] == 12


#  businessrule errors -> 400

@pytest.mark.parametrize(
    "params, code, field",
    [
        ({"minPrice": 600000, "maxPrice": 500000}, "INVALID_PRICE_RANGE", "minPrice"),
        ({"pageSize": 0}, "INVALID_PAGE_SIZE", "pageSize"),
        ({"page": 0}, "INVALID_VALUE", "page"),
        ({"targetBudget": 0}, "INVALID_VALUE", "targetBudget"),
        ({"keyword": "!!!"}, "INVALID_KEYWORD", "keyword"),
    ],
)
def test_rule_violations_return_400(client, params, code, field):
    response = client.get(URL, params=params)
    assert response.status_code == 400
    error = response.json()["error"]
    assert (error["code"], error["field"]) == (code, field)
    assert error["message"]


#  wrong types -> 400(FastAPI default 422 )  

@pytest.mark.parametrize(
    "params, field",
    [
        ({"minPrice": "abc"}, "minPrice"),
        ({"pageSize": "ten"}, "pageSize"),
        ({"minBedrooms": "2.5"}, "minBedrooms"),
    ],
)
def test_wrong_types_return_400_same_shape(client, params, field):
    response = client.get(URL, params=params)
    assert response.status_code == 400
    error = response.json()["error"]
    assert (error["code"], error["field"]) == ("INVALID_PARAMETER", field)


# CORS 

def test_cors_allows_frontend_origin(client):
    response = client.get(URL, headers={"Origin": "http://localhost:5173"})
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"