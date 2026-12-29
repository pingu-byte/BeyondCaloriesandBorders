"""Every chart in the article, one function each. All return a Plotly figure.

Redone in Python from the team's plotly.R, eda.R, ObesityMalnourishmentVizs.qmd,
Parsa.qmd and hannah.ipynb.
"""
from pathlib import Path

import circlify
import country_converter as coco
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parent
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"

# The team's palette
NAVY, GREEN, SKY, ORANGE, RED, BLACK = "#140D4F", "#598B2C", "#42CAFD", "#FFA400", "#92140C", "#1C0B19"
PLOT_BG, GRID, INK = "#FCFFFC", "#E3ECF5", "#1C0B19"
REGION = {"Africa": GREEN, "Europe": NAVY}
REGION_AVG = {"Africa": ORANGE, "Europe": SKY}
FONT = "Palatino, 'Palatino Linotype', 'Book Antiqua', Georgia, serif"


# ---------- helpers ----------

def style(fig, title, height, **layout):
    fig.update_layout(
        title=dict(text=f"<b>{title}</b>", x=0, xref="paper", font_size=20),
        font=dict(family=FONT, color=INK, size=13),
        plot_bgcolor=PLOT_BG, paper_bgcolor="white",
        height=height, margin=dict(l=60, r=20, t=60, b=50),
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    fig.update_layout(**layout)
    return fig


def animate(fig, names, prefix, duration=500, y=-0.2):
    """Add the Play / Pause buttons and the time slider."""
    def step(ms):
        return dict(frame=dict(duration=ms, redraw=False), transition=dict(duration=ms), mode="immediate")

    fig.update_layout(
        updatemenus=[dict(
            type="buttons", direction="left", showactive=False, x=0, y=y, xanchor="left", yanchor="top",
            pad=dict(t=22), buttons=[
                dict(label="Play", method="animate", args=[None, {**step(duration), "fromcurrent": True}]),
                dict(label="Pause", method="animate", args=[[None], step(0)]),
            ])],
        sliders=[dict(
            x=0.2, len=0.78, y=y, yanchor="top", pad=dict(t=5),
            currentvalue=dict(prefix=prefix, xanchor="right", font=dict(size=14, color=INK)),
            steps=[dict(label=n, method="animate", args=[[n], step(duration)]) for n in names])],
    )


def iso3(names):
    return coco.convert(list(names), to="ISO3", not_found=None)


# ---------- 1. GDP and calorie supply, worldwide (was a Flourish embed) ----------

def world_energy_data():
    df = pd.read_csv(RAW / "world_energy_and_gdp.csv", dtype={"Area Code (M49)": str})
    df["Year"] = df["Year"].str[:4].astype(int)
    df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
    is_gdp = df["Item"].str.startswith("Gross")
    energy = df[~is_gdp][["Area", "Year", "Value"]].rename(columns={"Value": "Energy"})
    gdp = df[is_gdp][["Area", "Year", "Value"]].rename(columns={"Value": "GDP"})
    out = energy.merge(gdp, on=["Area", "Year"]).dropna()
    names = out["Area"].drop_duplicates()
    continent = dict(zip(names, coco.convert(list(names), to="continent")))
    continent["Cyprus"] = "Asia"
    out["Continent"] = out["Area"].map(continent).replace("America", "Americas")
    return out[out["Year"] <= 2020]


def world_energy():
    df = world_energy_data()
    panels = ["Africa", "Americas", "Asia", "Europe", "Oceania"]
    levels = {"Sufficient (100% or more)": SKY, "Insufficient (under 100%)": RED}
    fig = make_subplots(rows=2, cols=3, subplot_titles=panels, shared_xaxes="all", shared_yaxes="all",
                        horizontal_spacing=0.03, vertical_spacing=0.1)

    def traces(year):
        out = []
        for i, cont in enumerate(panels):
            now = df[(df["Year"] == year) & (df["Continent"] == cont)]
            enough = now["Energy"] >= 100
            for (label, color), part in zip(levels.items(), [now[enough], now[~enough]]):
                out.append(go.Scatter(
                    x=part["GDP"], y=part["Energy"], ids=part["Area"], mode="markers", name=label,
                    text=part["Area"], legendgroup=label, showlegend=i == 0,
                    # Bigger bubble = further from 100%, as in the original
                    marker=dict(color=color, opacity=0.75, size=7 + (part["Energy"] - 100).abs() * 0.3,
                                line=dict(color="white", width=1)),
                    hovertemplate="<b>%{text}</b><br>Calorie supply: %{y:.0f}% of need"
                                  "<br>GDP per capita: $%{x:,.0f}<extra></extra>"))
            angola = now[now["Area"] == "Angola"]
            out.append(go.Scatter(x=angola["GDP"], y=angola["Energy"], ids=angola["Area"], mode="text",
                                  text=["<b>Angola</b>"] * len(angola), textposition="bottom center",
                                  showlegend=False, hoverinfo="skip"))
        return out

    years = sorted(df["Year"].unique())
    for i, tr in enumerate(traces(years[0])):
        panel = i // 3
        fig.add_trace(tr, row=panel // 3 + 1, col=panel % 3 + 1)
    fig.frames = [go.Frame(name=str(y), data=traces(y), traces=list(range(15))) for y in years]
    fig.add_hline(y=100, line=dict(color="#777", width=1, dash="dot"))
    style(fig, "GDP per Capita and Calorie Supply, 2000–2020", 640,
          legend=dict(x=0.69, y=0.3, xanchor="left", yanchor="middle"), margin=dict(l=60, r=20, t=80, b=130))
    fig.update_xaxes(type="log", range=[2.7, 5.15], tickvals=[1000, 10000, 100000], ticktext=["$1k", "$10k", "$100k"])
    fig.update_xaxes(showticklabels=True, row=1, col=3)
    fig.update_xaxes(visible=False, row=2, col=3)
    fig.update_yaxes(range=[65, 172], ticksuffix="%")
    fig.update_yaxes(visible=False, row=2, col=3)
    fig.update_layout(shapes=[s for s in fig.layout.shapes if s.xref != "x6 domain"])
    fig.add_annotation(text="GDP per capita (2017 international dollars, log scale)", x=0.5, y=-0.1,
                       xref="paper", yref="paper", showarrow=False, yanchor="top")
    fig.update_yaxes(title="Calorie supply, % of need", col=1)
    animate(fig, [str(y) for y in years], "Year: ", y=-0.14)
    return fig


# ---------- 2. Population by continent ----------

def population():
    df = pd.read_csv(RAW / "population_by_continent.csv", index_col="continent")
    colors = {"Asia": SKY, "Africa": GREEN, "Europe": NAVY, "North America": ORANGE,
              "South America": BLACK, "Oceania": RED}
    fig = go.Figure()
    for name, color in colors.items():
        fig.add_trace(go.Scatter(x=df.columns.astype(int), y=df.loc[name] / 1e9, name=name, mode="lines+markers",
                                 line=dict(color=color, width=2), marker_size=8,
                                 hovertemplate="%{y:.2f} billion"))
    style(fig, "Population Growth by Continent", 480, hovermode="x unified")
    fig.update_yaxes(title="Population", ticksuffix="B", rangemode="tozero")
    fig.update_xaxes(title="Year")
    return fig


# ---------- 3. Severe food insecurity by gender (was a Flourish embed) ----------

def gender_data():
    df = pd.read_csv(CLEAN / "foodinsecuritybygender.csv")
    cols = {"AVG_PercentFemale": "Women", "AVG_PercentMale": "Men"}
    for col, name in cols.items():
        # Periods with no survey stay blank, so they do not pull the average down.
        # "<0.5" is treated as 0.5, the same way the article treats "<2.5".
        df[name] = pd.to_numeric(df[col].replace("<0.5", "0.5"), errors="coerce")
    return df.groupby(["Region", "Area"], as_index=False)[["Women", "Men"]].mean()


SHORT = {"Central African Republic": "Central African Rep.", "Democratic Republic of the Congo": "DR Congo",
         "United Republic of Tanzania": "Tanzania", "Cote d'Ivoire": "Côte d'Ivoire"}


def gender_bubbles():
    df = gender_data()
    fig = go.Figure()
    counts = {}
    for sex in ["Women", "Men"]:
        before = len(fig.data)
        nested = [{"id": region, "datum": part[sex].sum(),
                   "children": [{"id": a, "datum": v} for a, v in zip(part["Area"], part[sex]) if v > 0]}
                  for region, part in df.groupby("Region")]
        circles = circlify.circlify(nested, show_enclosure=False)
        # Draw each continent, then the countries that sit inside it
        for top in (c for c in circles if c.level == 1):
            region = top.ex["id"]
            fig.add_trace(go.Scatter(**outline(top), fillcolor=tint(REGION[region]), line=dict(color=REGION[region], width=1),
                                     name=region, legendgroup=region, showlegend=True, hoverinfo="skip"))
            inside = [c for c in circles if c.level == 2 and (c.x - top.x) ** 2 + (c.y - top.y) ** 2 < top.r ** 2]
            for c in inside:
                fig.add_trace(go.Scatter(
                    **outline(c), fillcolor=REGION[region], line=dict(color="white", width=1), hoveron="fills",
                    text=f"<b>{c.ex['id']}</b><br>{sex}: {c.ex['datum']:.1f}%", hoverinfo="text", showlegend=False))
            labels = {c.ex["id"]: SHORT.get(c.ex["id"], c.ex["id"]).replace(" ", "<br>") for c in inside}
            width = lambda c: max(len(word) for word in labels[c.ex["id"]].split("<br>")) * 0.0165
            big = [c for c in inside if c.r > 0.06 and width(c) < 2 * c.r
                   and labels[c.ex["id"]].count("<br>") * 0.045 < c.r]
            fig.add_trace(go.Scatter(x=[c.x for c in big], y=[c.y for c in big], mode="text", showlegend=False,
                                     text=[f"{labels[c.ex['id']]}<br>{c.ex['datum']:.1f}%" for c in big],
                                     textfont=dict(color="white", size=11), hoverinfo="skip"))
        counts[sex] = len(fig.data) - before

    n = counts["Women"]
    for i, tr in enumerate(fig.data):
        tr.visible = i < n
    total = len(fig.data)
    style(fig, "Severe Food Insecurity Rate in Africa and Europe by Gender (2014–2022)", 690,
          legend=dict(orientation="h", x=1, xanchor="right", y=1.0, yanchor="bottom"),
          margin=dict(l=10, r=10, t=100, b=10), plot_bgcolor="white",
          updatemenus=[dict(type="buttons", direction="right", x=0, y=1.0, xanchor="left", yanchor="bottom",
                            buttons=[dict(label=s, method="update",
                                          args=[{"visible": [(i < n) == (s == "Women") for i in range(total)]}])
                                     for s in ["Women", "Men"]])])
    fig.update_xaxes(visible=False, range=[-1, 1], fixedrange=True)
    fig.update_yaxes(visible=False, range=[-0.83, 0.83], fixedrange=True, scaleanchor="x")
    return fig


def outline(c, points=60):
    from math import cos, pi, sin
    turn = [2 * pi * i / points for i in range(points + 1)]
    return dict(x=[round(c.x + c.r * cos(t), 4) for t in turn], y=[round(c.y + c.r * sin(t), 4) for t in turn],
                mode="lines", fill="toself")


def tint(hex_color, alpha=0.12):
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{g},{b},{alpha})"


# ---------- 4. Obesity and malnourishment ----------

def health_data():
    """Obesity by year, joined to the undernourishment average starting that year."""
    obesity = pd.read_csv(CLEAN / "obesityadults.csv").rename(columns={"Percent": "Obesity"})
    under = pd.read_csv(CLEAN / "undernourishment.csv")
    under["Year"] = under["YearPeriod"].str[:4].astype(int)
    df = obesity.merge(under[["Area", "Year", "AVG_Percent"]], on=["Area", "Year"])
    return df[df["Year"] <= 2016]


def health_by_year():
    df = health_data()
    # Count "<2.5" as 2.5, as the maps do, so low-rate countries stay in the average
    df["Malnourishment"] = pd.to_numeric(df["AVG_Percent"].replace("<2.5", "2.5"), errors="coerce")
    return df.groupby(["Region", "Year"])[["Obesity", "Malnourishment"]].mean().round(2)


def health_bars():
    avg = health_by_year()
    fig = make_subplots(rows=2, cols=2, shared_xaxes=True, shared_yaxes=True, column_titles=["Europe", "Africa"],
                        horizontal_spacing=0.04, vertical_spacing=0.07)
    for row, measure in enumerate(["Obesity", "Malnourishment"], 1):
        for col, region in enumerate(["Europe", "Africa"], 1):
            s = avg.loc[region, measure]
            change = s.diff().map(lambda d: "" if pd.isna(d) else f" ({d:+.2f} points on the year before)")
            fig.add_trace(go.Bar(x=s.index, y=s, marker_color=REGION[region], showlegend=False, customdata=change,
                                 hovertemplate="<b>%{x}</b>: %{y:.2f}%%{customdata}<extra>" + region + "</extra>"),
                          row=row, col=col)
        fig.update_yaxes(title=f"<b>{measure} rate</b>", row=row, col=1)
    style(fig, "Average Obesity and Malnourishment Rates, 2000–2016", 600, bargap=0.18, margin=dict(l=60, r=20, t=90, b=40))
    fig.update_yaxes(range=[0, 28], tickvals=[0, 5, 10, 15, 20, 25], ticksuffix="%")
    fig.update_xaxes(tickvals=list(range(2000, 2017, 4)), showgrid=False)
    return fig


def country_averages():
    df = health_data()
    # Here "<2.5" is treated as 2.5, as the article explains
    df["Malnourishment"] = pd.to_numeric(df["AVG_Percent"].replace("<2.5", "2.5"), errors="coerce")
    df = df.dropna(subset=["Malnourishment"])
    return df.groupby(["Region", "Area"], as_index=False)[["Obesity", "Malnourishment"]].mean().round(2)


def health_map(measure):
    df = country_averages()
    fig = go.Figure(go.Choropleth(
        locations=iso3(df["Area"]), z=df[measure], text=df["Area"],
        colorscale=["#63B8FF", "#3A5FCD", "#EE2C2C", "#8B1A1A"],
        marker_line=dict(color="black", width=0.5), colorbar=dict(title="<b>Rate</b>", ticksuffix="%", len=0.6),
        hovertemplate="<b>%{text}</b><br>" + measure + " rate: %{z:.2f}%<extra></extra>"))
    style(fig, f"Average {measure} Rate, 2000–2016", 760, margin=dict(l=0, r=0, t=60, b=10))
    fig.update_geos(projection_type="equirectangular", lonaxis_range=[-30, 60], lataxis_range=[-40, 82],
                    resolution=50, showland=True, landcolor="aliceblue", showcountries=True,
                    countrycolor="#666", countrywidth=0.5, showlakes=False, showframe=True)
    return fig


# ---------- 5. Political stability ----------

def stability_gdp_data():
    politics = pd.read_csv(CLEAN / "politicalstability.csv")
    gdp = pd.read_csv(CLEAN / "gdp.csv")
    df = politics.merge(gdp[["Area", "Year", "GDP_PerCapita"]], on=["Area", "Year"])
    # As in the R code, keep only countries that also have calorie supply figures
    df = df[df["Area"].isin(pd.read_csv(CLEAN / "energyadequacy.csv")["Area"])]
    return df[df["Year"].between(2002, 2021)].dropna(subset=["Index", "GDP_PerCapita"])


def stability_food_data():
    """Three-year average of political stability, next to protein and energy supply."""
    df = pd.read_csv(CLEAN / "politicalstability.csv").sort_values(["Area", "Year"])
    near = df.groupby("Area")["Index"]
    df["Index"] = (near.shift(1) + df["Index"] + near.shift(-1)) / 3
    df["YearPeriod"] = (df["Year"] - 1).astype(str) + "-" + (df["Year"] + 1).astype(str)
    for name in ["energyadequacy", "proteinsupply"]:
        table = pd.read_csv(CLEAN / f"{name}.csv").drop(columns=["Region", "PrimaryColonizer"])
        df = df.merge(table, on=["Area", "YearPeriod"])
    return df.dropna(subset=["Index", "AVG_Percent", "TotalProtein", "AnimalProtein"])


# Countries without data for every period: counted in the continent averages, not drawn
INCOMPLETE = ["Comoros", "Democratic Republic of the Congo", "Libya", "Montenegro",
              "Serbia", "Seychelles", "South Sudan", "Sudan"]


def stability_traces(now, x, x_label, x_format, legend=True, hide=()):
    out = []
    drawn = now[~now["Area"].isin(hide)]
    for region, color in REGION.items():
        part = drawn[drawn["Region"] == region]
        out.append(go.Scatter(
            x=part[x], y=part["Index"], ids=part["Area"], text=part["Area"], mode="markers", name=region,
            legendgroup=region, showlegend=legend, marker=dict(size=11, color=color, opacity=0.7),
            hovertemplate=f"<b>%{{text}}</b><br>{x_label}: %{{x:{x_format}}}<br>Stability: %{{y:.2f}}<extra></extra>"))
    for region, color in REGION_AVG.items():
        mean = now[now["Region"] == region][[x, "Index"]].mean()
        out.append(go.Scatter(
            x=[mean[x]], y=[mean["Index"]], ids=[region], mode="markers", name=f"{region} average",
            legendgroup=f"{region} average", showlegend=legend,
            marker=dict(size=34, color=color, opacity=0.6, line=dict(color=INK, width=1)),
            hovertemplate=f"<b>{region} average</b><br>{x_label}: %{{x:{x_format}}}<br>Stability: %{{y:.2f}}<extra></extra>"))
    return out


def stability_notes(fig, x, **ref):
    for y, word, side in [(2.6, "stable", "top"), (-2.6, "unstable", "bottom")]:
        arrow = "↑" if word == "stable" else "↓"
        fig.add_annotation(x=x, y=y, text=f"{arrow} Perceived as politically <i>{word}</i>", showarrow=False,
                           xanchor="right", yanchor=side, font_size=11, **ref)


def stability_gdp():
    df = stability_gdp_data()
    years = sorted(df["Year"].unique())
    draw = lambda y: stability_traces(df[df["Year"] == y], "GDP_PerCapita", "GDP per capita", "$,.0f")
    fig = go.Figure(draw(years[0]), frames=[go.Frame(name=str(y), data=draw(y)) for y in years])
    fig.add_hline(y=0, line=dict(color="darkgrey", width=2), layer="below")
    style(fig, "Political Stability Index vs GDP Per Capita", 600,
          legend=dict(orientation="h", x=0, y=1.0, yanchor="bottom"), margin=dict(l=60, r=20, t=90, b=130))
    fig.update_xaxes(title="GDP per capita (2017 international dollars)", range=[-5000, 127000], tickformat="$,.0f")
    fig.update_yaxes(title="Political Stability Index", range=[-2.75, 2.75])
    stability_notes(fig, 125000)
    animate(fig, [str(y) for y in years], "Year: ", y=-0.17)
    return fig


def stability_food():
    df = stability_food_data()
    periods = sorted(df["YearPeriod"].unique())

    def draw(p):
        now = df[df["YearPeriod"] == p]
        return (stability_traces(now, "TotalProtein", "Protein (g/day)", ".1f", hide=INCOMPLETE)
                + stability_traces(now, "AVG_Percent", "Energy adequacy (%)", ".0f", legend=False, hide=INCOMPLETE))

    fig = make_subplots(rows=1, cols=2, shared_yaxes=True, horizontal_spacing=0.04)
    for i, tr in enumerate(draw(periods[0])):
        fig.add_trace(tr, row=1, col=i // 4 + 1)
    fig.frames = [go.Frame(name=p, data=draw(p), traces=list(range(8))) for p in periods]
    fig.add_hline(y=0, line=dict(color="darkgrey", width=2), layer="below")
    fig.add_vline(x=100, line=dict(color="darkgrey", width=2), layer="below", row=1, col=2)
    style(fig, "Political Stability Index vs Per Capita Food Supply", 600,
          legend=dict(orientation="h", x=0, y=1.0, yanchor="bottom"), margin=dict(l=60, r=20, t=90, b=130))
    fig.update_xaxes(title="Protein (g/day)", range=[24, 156], row=1, col=1)
    fig.update_xaxes(title="Dietary energy adequacy", range=[55, 165], ticksuffix="%", row=1, col=2)
    fig.update_yaxes(range=[-2.75, 2.75])
    fig.update_yaxes(title="Political Stability Index", col=1)
    stability_notes(fig, 154, row=1, col=1)
    fig.add_annotation(x=98, y=-2.6, text="← <i>Not enough</i> energy", showarrow=False, xanchor="right",
                       yanchor="bottom", font_size=11, row=1, col=2)
    fig.add_annotation(x=102, y=-2.6, text="<i>Enough</i> energy →", showarrow=False, xanchor="left",
                       yanchor="bottom", font_size=11, row=1, col=2)
    animate(fig, periods, "Three-year average: ", y=-0.17)
    return fig
