import { useState, type FormEvent } from "react";
import type { SearchCriteria } from "../types";

export interface FieldError {
  field: string;
  message: string;
}

type FormValues = {
  minPrice: string;
  maxPrice: string;
  minBedrooms: string;
  city: string;
  keyword: string;
  targetBudget: string;
  pageSize: string;
};

const EMPTY: FormValues = {
  minPrice: "",
  maxPrice: "",
  minBedrooms: "",
  city: "",
  keyword: "",
  targetBudget: "",
  pageSize: "10",
};

function toNumber(value: string): number | undefined {
  return value.trim() === "" ? undefined : Number(value);
}

function toText(value: string): string | undefined {
  return value.trim() === "" ? undefined : value.trim();
}

interface SearchFormProps {
  onSearch: (criteria: SearchCriteria) => void;
  fieldError: FieldError | null;
  disabled: boolean;
}

export default function SearchForm({ onSearch, fieldError, disabled }: SearchFormProps) {
  const [values, setValues] = useState<FormValues>(EMPTY);

  function update(name: keyof FormValues, value: string) {
    setValues((prev) => ({ ...prev, [name]: value }));
  }

  function errorFor(name: keyof FormValues): string | undefined {
    return fieldError?.field === name ? fieldError.message : undefined;
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSearch({
      minPrice: toNumber(values.minPrice),
      maxPrice: toNumber(values.maxPrice),
      minBedrooms: toNumber(values.minBedrooms),
      city: toText(values.city),
      keyword: toText(values.keyword),
      targetBudget: toNumber(values.targetBudget),
      pageSize: Number(values.pageSize),
    });
  }

  return (
    <form onSubmit={handleSubmit} noValidate>
      <Field label="Min price" name="minPrice" type="number" value={values.minPrice} onChange={update} error={errorFor("minPrice")} />
      <Field label="Max price" name="maxPrice" type="number" value={values.maxPrice} onChange={update} error={errorFor("maxPrice")} />
      <Field label="Min bedrooms" name="minBedrooms" type="number" value={values.minBedrooms} onChange={update} error={errorFor("minBedrooms")} />
      <Field label="City" name="city" value={values.city} onChange={update} error={errorFor("city")} placeholder="e.g. Reston" />
      <Field label="Keyword" name="keyword" value={values.keyword} onChange={update} error={errorFor("keyword")} placeholder="e.g. metro" />
      <Field label="Target budget" name="targetBudget" type="number" value={values.targetBudget} onChange={update} error={errorFor("targetBudget")} placeholder="e.g. 450000" />

      <label>
        Results per page
        <select value={values.pageSize} onChange={(e) => update("pageSize", e.target.value)}>
          <option value="5">5</option>
          <option value="10">10</option>
          <option value="20">20</option>
        </select>
      </label>

      <div className="actions">
        <button type="submit" disabled={disabled}>
          Search
        </button>
        <button type="button" onClick={() => setValues(EMPTY)} disabled={disabled}>
          Reset
        </button>
      </div>
    </form>
  );
}

interface FieldProps {
  label: string;
  name: keyof FormValues;
  value: string;
  onChange: (name: keyof FormValues, value: string) => void;
  error?: string;
  type?: "text" | "number";
  placeholder?: string;
}

function Field({ label, name, value, onChange, error, type = "text", placeholder }: FieldProps) {
  return (
    <label>
      {label}
      <input
        name={name}
        type={type}
        value={value}
        placeholder={placeholder}
        onChange={(e) => onChange(name, e.target.value)}
        aria-invalid={error ? true : undefined}
      />
      {error && <span className="field-error">{error}</span>}
    </label>
  );
}