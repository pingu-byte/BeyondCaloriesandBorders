"""Turn the raw FAO files into the tidy tables the site uses.

Python version of the team's R script, cleaning.R.
Run it with:  python python/clean_data.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"

NOT_EUROPE = ["Canada", "Bermuda", "Greenland", "United States of America"]
KEYS = ["Area", "Region", "PrimaryColonizer"]


def read_raw(name):
    # The FAO files are Latin-1, which is what makes "Côte d'Ivoire" awkward.
    df = pd.read_csv(RAW / name, dtype=str, encoding="latin-1", keep_default_na=False)
    # colonydata.csv spells it without the accent, so match that before joining.
    df["Area"] = df["Area"].str.replace("Côte", "Cote")
    return df


def load_all():
    europe = read_raw("europe_north_america.csv")
    europe = europe[~europe["Area"].isin(NOT_EUROPE)].assign(Region="Europe")
    africa = read_raw("africa.csv").assign(Region="Africa")
    colony = pd.read_csv(RAW / "colonydata.csv", keep_default_na=False)
    colony = colony[["AfricanCountry", "PrimaryColonizer"]]
    both = pd.concat([europe, africa], ignore_index=True)
    return both.merge(colony, left_on="Area", right_on="AfricanCountry", how="left")


def indicator(df, item, value_name, yearly):
    """Pull one indicator out and reshape it to one row per country and year.

    FAO mixes single years (Y2000) and three-year averages (Y20002002).
    """
    # "Value" drops the confidence-interval rows some indicators also carry.
    rows = df[(df["Item"] == item) & (df["Element"] == "Value")]
    digits = 4 if yearly else 8
    years = [c for c in df.columns if c[0] == "Y" and c[1:].isdigit() and len(c) == digits + 1]
    long = rows.melt(id_vars=KEYS, value_vars=years, var_name="Year", value_name=value_name)
    long["Year"] = long["Year"].str[1:]
    if yearly:
        long["Year"] = long["Year"].astype(int)
    else:
        long["Year"] = long["Year"].str[:4] + "-" + long["Year"].str[4:]
        long = long.rename(columns={"Year": "YearPeriod"})
    return long.sort_values(["Area", long.columns[3]]).reset_index(drop=True)


ENERGY = "Average dietary energy supply adequacy (percent) (3-year average)"
GDP = "Gross domestic product per capita, PPP, (constant 2017 international $)"
UNDERNOURISHED = "Prevalence of undernourishment (percent) (3-year average)"
INSECURE = "Prevalence of severe food insecurity in the {} adult population (percent) (3-year average)"
OBESITY = "Prevalence of obesity in the adult population (18 years and older)"
POLITICAL = "Political stability and absence of violence/terrorism (index)"
PROTEIN = "Average protein supply (g/cap/day) (3-year average)"
ANIMAL = "Average supply of protein of animal origin (g/cap/day) (3-year average)"


def main():
    CLEAN.mkdir(parents=True, exist_ok=True)
    df = load_all()
    on = KEYS + ["YearPeriod"]
    tables = {
        "gdp": indicator(df, GDP, "GDP_PerCapita", yearly=True),
        "energyadequacy": indicator(df, ENERGY, "AVG_Percent", yearly=False),
        "undernourishment": indicator(df, UNDERNOURISHED, "AVG_Percent", yearly=False),
        "obesityadults": indicator(df, OBESITY, "Percent", yearly=True),
        "politicalstability": indicator(df, POLITICAL, "Index", yearly=True),
        "foodinsecuritybygender": indicator(
            df, INSECURE.format("female"), "AVG_PercentFemale", yearly=False
        ).merge(indicator(df, INSECURE.format("male"), "AVG_PercentMale", yearly=False), on=on, how="outer"),
        "proteinsupply": indicator(df, PROTEIN, "TotalProtein", yearly=False).merge(
            indicator(df, ANIMAL, "AnimalProtein", yearly=False), on=on, how="outer"
        ),
    }
    for name, table in tables.items():
        table.to_csv(CLEAN / f"{name}.csv", index=False)
        print(f"{name}: {len(table)} rows, {table['Area'].nunique()} countries")


if __name__ == "__main__":
    main()
