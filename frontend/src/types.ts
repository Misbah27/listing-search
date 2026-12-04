export type ListingStatus = "active" | "pending" | "sold";

export interface Listing {
  id: string;
  source: string;
  address: string;
  city: string;
  state: string;
  zip: string;
  price: number;
  bedrooms: number;
  bathrooms: number;
  sqft: number;
  latitude: number;
  longitude: number;
  listedDate: string; // ISO date, e.g. "2026-08-29"
  status: ListingStatus;
  description: string;
}

export interface SearchItem {
  listing: Listing;
  score: number;
}

export interface SearchResponse {
  items: SearchItem[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

export interface ApiErrorBody {
  error: {
    code: string;
    field: string | null;
    message: string;
  };
}

export interface SearchParams {
  minPrice?: number;
  maxPrice?: number;
  minBedrooms?: number;
  city?: string;
  keyword?: string;
  targetBudget?: number;
  page: number;
  pageSize: number;
}

export type SearchCriteria = Omit<SearchParams, "page">;