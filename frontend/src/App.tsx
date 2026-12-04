import { useState } from "react";
import { ApiError, searchListings } from "./api";
import type { SearchParams, SearchResponse } from "./types";

export default function App() {
  const [data, setData] = useState<SearchResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function run(params: SearchParams) {
    setError(null);
    setData(null);
    try {
      setData(await searchListings(params));
    } catch (err) {
      setError(err instanceof ApiError ? `${err.code}: ${err.message}` : String(err));
    }
  }

  return (
    <main>
      <h1>Listing Search (smoke test)</h1>
      <button onClick={() => run({ page: 1, pageSize: 3, targetBudget: 450000 })}>
        Valid search
      </button>
      <button onClick={() => run({ page: 1, pageSize: 3, minPrice: 600000, maxPrice: 500000 })}>
        Invalid search
      </button>
      {error && <p style={{ color: "crimson" }}>{error}</p>}
      {data && <pre>{JSON.stringify(data, null, 2)}</pre>}
    </main>
  );
}