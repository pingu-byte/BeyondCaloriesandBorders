import { useEffect, useState } from "react";

/** Page body with the "On this page" list, which follows the reader as they scroll. */
export default function Layout({ children }) {
  const [headings, setHeadings] = useState([]);
  const [active, setActive] = useState(null);

  useEffect(() => {
    const found = [...document.querySelectorAll("main h2[id]")];
    setHeadings(found.map((h) => ({ id: h.id, text: h.textContent })));
    const onScroll = () => {
      const passed = found.filter((h) => h.getBoundingClientRect().top < 120);
      setActive((passed.at(-1) ?? found[0])?.id);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const jump = (id) => document.getElementById(id)?.scrollIntoView({ behavior: "smooth" });

  return (
    <div className="page">
      <main>{children}</main>
      <aside aria-label="On this page">
        <p>On this page</p>
        {headings.map((h) => (
          <button key={h.id} type="button" className={h.id === active ? "active" : ""} onClick={() => jump(h.id)}>
            {h.text}
          </button>
        ))}
      </aside>
    </div>
  );
}
