import { useState } from "react";
import { ApiError, searchListings } from "./api";
import SearchForm from "./components/SearchForm";
import type { SearchCriteria, SearchResponse } from "./types";

export default function App() {
  const [data, setData] = useState<SearchResponse | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const [loading, setLoading] = useState(false);

  async function runSearch(criteria: SearchCriteria, page: number) {
    setLoading(true);
    setError(null);
    try {
      setData(await searchListings({ ...criteria, page }));
    } catch (err) {
      setData(null);
      setError(err instanceof ApiError ? err : new ApiError(String(err), "UNKNOWN", null));
    } finally {
      setLoading(false);
    }
  }

  const fieldError = error?.field ? { field: error.field, message: error.message } : null;

  return (
    <main>
      <h1>Listing Search</h1>
      <SearchForm onSearch={(criteria) => runSearch(criteria, 1)} fieldError={fieldError} disabled={loading} />

      {error && !error.field && <p role="alert" className="error">{error.message}</p>}
      {loading && <p>Loading…</p>}
      {data && <pre>{JSON.stringify(data, null, 2)}</pre>}
    </main>
  );
}