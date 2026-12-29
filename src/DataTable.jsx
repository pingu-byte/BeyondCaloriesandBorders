import { useMemo, useState } from "react";

const compare = (a, b) => {
  if (a === null || a === "") return 1; // blanks last
  if (b === null || b === "") return -1;
  return typeof a === "number" && typeof b === "number" ? a - b : String(a).localeCompare(String(b));
};

export default function DataTable({ columns, rows, label }) {
  const [query, setQuery] = useState("");
  const [size, setSize] = useState(5);
  const [page, setPage] = useState(0);
  const [sort, setSort] = useState({ col: null, down: false });

  const shown = useMemo(() => {
    const words = query.toLowerCase().split(/\s+/).filter(Boolean);
    const hits = rows.filter((r) => {
      const line = r.join(" ").toLowerCase();
      return words.every((w) => line.includes(w));
    });
    if (sort.col === null) return hits;
    return [...hits].sort((a, b) => {
      const [x, y] = [a[sort.col], b[sort.col]];
      const blank = [x, y].some((v) => v === null || v === "");
      return sort.down && !blank ? -compare(x, y) : compare(x, y);
    });
  }, [rows, query, sort]);

  const numeric = useMemo(() => columns.map((_, i) => rows.some((r) => typeof r[i] === "number")), [columns, rows]);
  const pages = Math.max(1, Math.ceil(shown.length / size));
  const first = page * size;
  const count = shown.length.toLocaleString();

  return (
    <div className="datatable">
      <div className="controls">
        <label>
          Show{" "}
          <select value={size} onChange={(e) => { setSize(Number(e.target.value)); setPage(0); }}>
            {[5, 10, 25, 50, 100].map((n) => <option key={n}>{n}</option>)}
          </select>{" "}
          entries
        </label>
        <label>
          Search:{" "}
          <input type="search" value={query} onChange={(e) => { setQuery(e.target.value); setPage(0); }} />
        </label>
      </div>
      <div className="scroll">
        <table aria-label={label}>
          <thead>
            <tr>
              {columns.map((c, i) => (
                <th
                  key={c}
                  className={numeric[i] ? "num" : ""}
                  aria-sort={sort.col === i ? (sort.down ? "descending" : "ascending") : "none"}
                >
                  <button type="button" onClick={() => { setSort({ col: i, down: sort.col === i && !sort.down }); setPage(0); }}>
                    {c} <span aria-hidden="true">{sort.col !== i ? "↕" : sort.down ? "↓" : "↑"}</span>
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {shown.slice(first, first + size).map((r, i) => (
              <tr key={first + i}>
                {r.map((v, j) => <td key={j} className={numeric[j] ? "num" : ""}>{v}</td>)}
              </tr>
            ))}
            {shown.length === 0 && <tr><td colSpan={columns.length}>No matching rows</td></tr>}
          </tbody>
        </table>
      </div>
      <div className="controls">
        <span>{shown.length ? `Showing ${first + 1} to ${Math.min(first + size, shown.length)} of ${count} entries` : ""}</span>
        <span className="pager">
          <button type="button" disabled={page === 0} onClick={() => setPage(page - 1)}>Previous</button>
          Page {page + 1} of {pages.toLocaleString()}
          <button type="button" disabled={page >= pages - 1} onClick={() => setPage(page + 1)}>Next</button>
        </span>
      </div>
    </div>
  );
}
