interface PaginationProps {
  page: number;
  totalPages: number;
  total: number;
  disabled: boolean;
  onPageChange: (page: number) => void;
}

export default function Pagination({ page, totalPages, total, disabled, onPageChange }: PaginationProps) {
  if (totalPages === 0) return null;

  return (
    <nav aria-label="Pagination" className="pagination">
      <button onClick={() => onPageChange(page - 1)} disabled={disabled || page <= 1}>
        ← Previous
      </button>
      <span>
        Page {page} of {totalPages} · {total} results
      </span>
      <button onClick={() => onPageChange(page + 1)} disabled={disabled || page >= totalPages}>
        Next →
      </button>
    </nav>
  );
}