import { useEffect, useRef } from "react";
import "./mapOutlines.js";
import Plotly from "plotly.js-dist-min";
import figures from "./generated/figures.json";

const CONFIG = { responsive: true, displayModeBar: false };

/** Draws one of the figures made by python/charts.py. */
export default function Chart({ name }) {
  const ref = useRef(null);

  useEffect(() => {
    const el = ref.current;
    // Plotly changes the objects it is given, so hand it a copy
    const { data, layout, frames } = structuredClone(figures[name]);
    Plotly.newPlot(el, { data, layout, frames, config: CONFIG });
    return () => Plotly.purge(el);
  }, [name]);

  return (
    <div className="chart-scroll">
      <div className="chart" ref={ref} style={{ height: figures[name].layout.height }} />
    </div>
  );
}
