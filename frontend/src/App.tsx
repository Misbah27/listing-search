import { useRef, useState } from "react";
import { ApiError, searchListings } from "./api";
import Pagination from "./components/Pagination";
import ResultsList from "./components/ResultsList";
import SearchForm from "./components/SearchForm";
import type { SearchCriteria, SearchResponse } from "./types";

export default function App() {
  const [criteria, setCriteria] = useState<SearchCriteria | null>(null);
  const [data, setData] = useState<SearchResponse | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const [loading, setLoading] = useState(false);
  const inFlight = useRef<AbortController | null>(null);

  async function runSearch(nextCriteria: SearchCriteria, page: number) {
    // Cancel whatever is still running: only the newest request may update the screen.
    inFlight.current?.abort();
    const controller = new AbortController();
    inFlight.current = controller;

    setLoading(true);
    setError(null);
    try {
      const result = await searchListings({ ...nextCriteria, page }, controller.signal);
      setData(result);
      setCriteria(nextCriteria);
    } catch (err) {
      if (controller.signal.aborted) return; // superseded by a newer request: ignore
      setData(null);
      setError(err instanceof ApiError ? err : new ApiError(String(err), "UNKNOWN", null));
    } finally {
      if (inFlight.current === controller) {
        inFlight.current = null;
        setLoading(false);
      }
    }
  }

  function goToPage(page: number) {
    if (criteria) runSearch(criteria, page);
  }

  const fieldError = error?.field ? { field: error.field, message: error.message } : null;
  const hasSearched = data !== null || error !== null;
  const noMatches = data !== null && data.total === 0;
  const pastLastPage = data !== null && data.total > 0 && data.items.length === 0;
  const hasResults = data !== null && data.items.length > 0;

  return (
    <main>
      <h1>Listing Search</h1>
      <SearchForm onSearch={(c) => runSearch(c, 1)} fieldError={fieldError} disabled={loading} />

      <p aria-live="polite" className="status">{loading ? "Searching…" : ""}</p>

      {error && !error.field && <p role="alert" className="error">{error.message}</p>}

      {!hasSearched && !loading && (
        <p className="hint">Enter any criteria (or none) and press Search to see listings.</p>
      )}

      {noMatches && <p>No listings match your search. Try widening your filters.</p>}

      {pastLastPage && data && (
        <p>
          Page {data.page} is past the end. There {data.totalPages === 1 ? "is" : "are"} only{" "}
          {data.totalPages} page{data.totalPages === 1 ? "" : "s"}.{" "}
          <button onClick={() => goToPage(data.totalPages)} disabled={loading}>
            Go to page {data.totalPages}
          </button>
        </p>
      )}

      {hasResults && data && (
        <div aria-busy={loading} className={loading ? "stale" : undefined}>
          <ResultsList items={data.items} startRank={(data.page - 1) * data.pageSize + 1} />
          <Pagination
            page={data.page}
            totalPages={data.totalPages}
            total={data.total}
            disabled={loading}
            onPageChange={goToPage}
          />
        </div>
      )}
    </main>
  );
}