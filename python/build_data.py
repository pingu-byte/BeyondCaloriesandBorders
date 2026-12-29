"""Write the charts and tables as JSON files for the React site.

Run it with:  python python/build_data.py
"""
import json
from pathlib import Path

import pandas as pd

import charts

OUT = Path(__file__).resolve().parent.parent / "src" / "generated"

FIGURES = {
    "world-energy": charts.world_energy,
    "population": charts.population,
    "gender": charts.gender_bubbles,
    "health-bars": charts.health_bars,
    "obesity-map": lambda: charts.health_map("Obesity"),
    "malnourishment-map": lambda: charts.health_map("Malnourishment"),
    "stability-gdp": charts.stability_gdp,
    "stability-food": charts.stability_food,
}


def tables():
    def clean(name):
        return pd.read_csv(charts.CLEAN / f"{name}.csv")

    colony = pd.read_csv(charts.RAW / "colonydata.csv", keep_default_na=False)
    colony = colony.loc[:, ~colony.columns.str.startswith("Unnamed")]
    gender = charts.gender_data()[["Area", "Region", "Women", "Men"]].sort_values("Area").round(2)
    return {
        "GDP": clean("gdp"),
        "Dietary Adequacy": clean("energyadequacy"),
        "Food Stability by Gender": gender,
        "Obesity": clean("obesityadults"),
        "Malnutrition": clean("undernourishment"),
        "Political Stability": clean("politicalstability"),
        "Protein Supply": clean("proteinsupply"),
        "Colonial Relationship": colony,
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    figures = {name: json.loads(make().to_json()) for name, make in FIGURES.items()}
    (OUT / "figures.json").write_text(json.dumps(figures, separators=(",", ":")))
    # to_json turns missing values into null
    data = [{"title": t, **json.loads(df.to_json(orient="split", index=False))} for t, df in tables().items()]
    (OUT / "tables.json").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
    print(f"Wrote {len(figures)} charts and {len(data)} tables to {OUT}")


if __name__ == "__main__":
    main()
