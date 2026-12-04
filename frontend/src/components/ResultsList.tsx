import type { SearchItem } from "../types";

const usd = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

interface ResultsListProps {
  items: SearchItem[];
  startRank: number;
}

export default function ResultsList({ items, startRank }: ResultsListProps) {
  return (
    <table className="results">
      <thead>
        <tr>
          <th>#</th>
          <th>Address</th>
          <th>City</th>
          <th className="num">Price</th>
          <th className="num">Beds</th>
          <th className="num">Baths</th>
          <th>Listed</th>
          <th>Source</th>
          <th className="num">Score</th>
        </tr>
      </thead>
      <tbody>
        {items.map(({ listing, score }, index) => (
          <tr key={`${listing.source}:${listing.id}`}>
            <td>{startRank + index}</td>
            <td>{listing.address}</td>
            <td>{listing.city}, {listing.state}</td>
            <td className="num">{usd.format(listing.price)}</td>
            <td className="num">{listing.bedrooms}</td>
            <td className="num">{listing.bathrooms}</td>
            <td>{listing.listedDate}</td>
            <td>{listing.source}</td>
            <td className="num">{score.toFixed(1)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}