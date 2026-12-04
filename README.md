# Listing Search

FastAPI backend + React/TypeScript frontend. Filter listings, rank by target budget and recency, page through results.

## Run

Backend (`backend/`, needs Python 3.12 and uv):

```bash
uv sync
uv run uvicorn app.api:app --reload     # http://localhost:8000/docs
uv run pytest
```

Frontend (`frontend/`, needs Node 20+):

```bash
npm install
npm run dev                             # http://localhost:5173
```

## API

`GET /api/listings/search` with `minPrice`, `maxPrice`, `minBedrooms`, `city`, `keyword`, `targetBudget`, `page`, `pageSize` (1-100, default 10).

All client errors return 400 as `{"error": {"code", "field", "message"}}`, including bad types like `minPrice=abc`.


## Scoring

Each result gets a score out of 100. 70% of it is how close the price is to the target budget and 30% is how recently it was listed.

For budget, I look at how far the price is from the target as a percentage. A house right at the budget gets full points and it drops off from there. Going over budget drops it twice as fast as going under, because most buyers can't really go over their budget but would still look at something a bit cheaper. So 10% under scores 0.9 and 10% over scores 0.8.

For recency, the score halves every 30 days. Listed today is 1.0, a month old is 0.5, two months is 0.25.

If no target budget is given, I just rank by recency.

When two listings end up with the same score, the newer one goes first, then the cheaper one. If they're still tied I sort by source and id, mainly so the order never changes between requests and the same listing doesn't show up on two pages.

The scoring function takes today's date as an input instead of reading the system clock. That keeps the tests from breaking as time passes.

## Decisions

- I use source + id to identify a listing because the same id can show up in different feeds.
- If one record in the file is bad, I skip it and log it. If the whole file is missing or broken, the server won't start.
- A search with no matches isn't treated as an error. Same for asking for a page that doesn't exist. Both return an empty list with the correct totals.
- I put the validation in my own code instead of relying on FastAPI. That way I can test it without running the server, and every error comes back in the same format.
- On the frontend, starting a new search cancels the previous request, so an older slow response can't replace newer results.

## Known gaps

- The same house can appear twice when it's in both feeds (A1/B7 is an example). I haven't merged these yet. I'd probably match them on coordinates and a cleaned-up address.
- Keyword search doesn't understand "no". Searching for "pets" will also return listings that say "No pets". A separate pets-allowed field would be the right fix.
- The sample listings are a few months old, so the recency scores are all pretty low right now and the budget ends up deciding most of the ranking.
- Everything is loaded in memory and pagination is page-number based. With real data volume I'd move to a database or search index and cursor-based paging.