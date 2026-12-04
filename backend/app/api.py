from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated

from fastapi import Depends, FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.errors import InvalidQueryError
from app.filters import Filters
from app.models import Listing
from app.repository import load_listings
from app.schemas import SearchResponse
from app.search import DEFAULT_PAGE_SIZE, SearchQuery, search


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.listings = load_listings()
    yield


app = FastAPI(title="Listing Search API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # dev server
    allow_methods=["GET"],
    allow_headers=["*"],
)


#  dependencies

def get_listings(request: Request) -> list[Listing]:
    return request.app.state.listings


def get_as_of() -> date:
    return date.today()


#  error handling 

def error_response(code: str, field: str | None, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=400,
        content={"error": {"code": code, "field": field, "message": message}},
    )


@app.exception_handler(InvalidQueryError)
async def handle_invalid_query(request: Request, exc: InvalidQueryError) -> JSONResponse:
    return error_response(exc.code, exc.field, exc.message)


@app.exception_handler(RequestValidationError)
async def handle_bad_parameter(request: Request, exc: RequestValidationError) -> JSONResponse:
    first = exc.errors()[0]
    loc = first.get("loc", ())
    field = str(loc[-1]) if loc else None
    return error_response("INVALID_PARAMETER", field, f"{field}: {first['msg']}")


# endpoint 

@app.get("/api/listings/search", response_model=SearchResponse)
def search_listings(
    listings: Annotated[list[Listing], Depends(get_listings)],
    as_of: Annotated[date, Depends(get_as_of)],
    min_price: Annotated[float | None, Query(alias="minPrice")] = None,
    max_price: Annotated[float | None, Query(alias="maxPrice")] = None,
    min_bedrooms: Annotated[int | None, Query(alias="minBedrooms")] = None,
    city: str | None = None,
    keyword: str | None = None,
    target_budget: Annotated[float | None, Query(alias="targetBudget")] = None,
    page: int = 1,
    page_size: Annotated[int, Query(alias="pageSize")] = DEFAULT_PAGE_SIZE,
) -> SearchResponse:
    query = SearchQuery(
        filters=Filters(
            min_price=min_price,
            max_price=max_price,
            min_bedrooms=min_bedrooms,
            city=city,
            keyword=keyword,
        ),
        target_budget=target_budget,
        page=page,
        page_size=page_size,
    )
    return SearchResponse.from_result(search(listings, query, as_of))