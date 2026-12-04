import type { ApiErrorBody, SearchParams, SearchResponse } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

export class ApiError extends Error {
  readonly code: string;
  readonly field: string | null;

  constructor(message: string, code: string, field: string | null) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.field = field;
  }
}

function toQueryString(params: SearchParams): string {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value === undefined || value === "") continue;
    query.set(key, String(value));
  }
  return query.toString();
}

export async function searchListings(
  params: SearchParams,
  signal?: AbortSignal,
): Promise<SearchResponse> {
  let response: Response;
  try {
    response = await fetch(
      `${API_BASE}/api/listings/search?${toQueryString(params)}`,
      { signal },
    );
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") throw err;
    throw new ApiError(
      "Could not reach the server. Is the backend running?",
      "NETWORK_ERROR",
      null,
    );
  }

  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as ApiErrorBody | null;
    throw new ApiError(
      body?.error.message ?? `Request failed (${response.status})`,
      body?.error.code ?? "HTTP_ERROR",
      body?.error.field ?? null,
    );
  }

  return (await response.json()) as SearchResponse;
}