import { useEffect, useState } from "react";
import Article from "./Article.jsx";
import DataPage from "./DataPage.jsx";

const CODE_URL = "https://github.com/pingu-byte/BeyondCaloriesandBorders";

export default function App() {
  const [page, setPage] = useState("article");

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [page]);

  const tab = (id, label) => (
    <button type="button" aria-current={page === id ? "page" : undefined} onClick={() => setPage(id)}>
      {label}
    </button>
  );

  return (
    <>
      <header className="navbar">
        <span className="brand">Project Website</span>
        <nav>
          {tab("article", "The Article")}
          {tab("data", "The Data")}
          <a href={CODE_URL} target="_blank" rel="noreferrer">The Code</a>
        </nav>
      </header>
      {page === "article" ? <Article /> : <DataPage />}
    </>
  );
}
