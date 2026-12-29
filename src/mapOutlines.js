// Plotly normally downloads country outlines when a map is drawn.
// Including them here (from plotly.js/dist/plotly-geo-assets.js) lets the maps work offline.
import world from "./assets/world_50m.json";

window.PlotlyGeoAssets = { topojson: { world_50m: world } };
