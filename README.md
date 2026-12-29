# Food Insecurity: A Trek Through Data

By Tori Edmunds, Parsa Keyvani, Hannah Kim, and Irene Tait (DSAN 5200).

The team's article, rebuilt as a React site. Python replaces all of the R code.

## Look at the site

Open `site/index.html` in a browser. It is one file with everything in it. Only the World Bank graph needs the internet.

## Change the site

You need Python 3.11 or later and Node 20.19 or later.

```
pip install -r python/requirements.txt
npm install
npm run dev        # live preview while you edit
npm run build      # writes dist/index.html
```

Run `npm run data` after changing anything in `python/`. If your computer calls Python `python3`, change that in the `data` line of `package.json`.

| To change | Edit |
|---|---|
| The article's words | `src/article.md` |
| A chart | `python/charts.py`, one function per chart |
| How the data is cleaned | `python/clean_data.py` |
| Page layout and colors | `src/*.jsx`, `src/styles.css` |

## Where the R code went

| Original | Now |
|---|---|
| `cleaning.R` | `python/clean_data.py` |
| `eda.R`, `plotly.R` | `stability_gdp`, `stability_food` in `python/charts.py` |
| `ObesityMalnourishmentVizs.qmd` | `health_bars`, `health_map` |
| `Parsa.qmd` and its Flourish chart | `world_energy` |
| `hannah.ipynb` and its Flourish chart | `population`, `gender_bubbles` |
| `index.qmd`, `Datatable.Rmd` | `src/article.md`, `src/DataPage.jsx` |

## What differs from the original site

- The two Flourish charts are redrawn from the data. Their published versions could not be opened while rebuilding, so the layout is new.
- The original malnourishment map used 2000–2020 averages, while the article quotes 2000–2016. The map now uses 2000–2016.
- The stability and GDP chart includes a few points for Sudan and Somalia that fell just off the old chart.
- `world_population.csv` was not in the project, so the continent totals come from the saved output in `hannah.ipynb`.
- The unused "About" page, which held only placeholder text, is gone.

## Corrected numbers

These were wrong in the original article. The charts, the table and the text now agree.

- **Gender averages.** Periods with no survey data were counted as 0%. The averages now use only periods with data, which run from 2014 to 2022. The Congo goes from 16.8% to 50.4% for women.
- **Men and women** were swapped in the paragraph under that chart.
- **Ten countries** were missing from the maps because their names did not match in R: Cabo Verde, Congo, Côte d'Ivoire, Czechia, Eswatini, Moldova, the Netherlands, Russia, Tanzania, and the UK. Adding them changes the continent averages, and Moldova (16.89%), not Albania (6.04%), has the highest malnourishment rate in Europe.
- **Yearly malnourishment bars.** Countries marked "<2.5%" were left out of each year's average, so Europe seemed to spike to 10.48% in 2004. They now count as 2.5%, as in the maps, and there is no spike. See the next section to undo this.

## Restoring the original malnourishment bars

1. In `health_by_year` in `python/charts.py`, change `df["AVG_Percent"].replace("<2.5", "2.5")` to `df["AVG_Percent"]`.
2. In `src/article.md`, swap the two paragraphs that start "Africa’s average malnourishment rate peaked" for the original ones below.
3. Run `npm run data`, then `npm run build`.

Original values for Europe, 2000 to 2016 (Africa's did not change): 6.55, 6.45, 6.37, 7.62, 10.48, 9.88, 10.32, 9.44, 7.66, 5.55, 4.03, 4.24, 4.38, 4.40, 4.28, 4.12, 3.60.

Original paragraphs:

> Africa’s average malnourishment rate peaked at 24.14% in 2000, while Europe reached its highest rate of 10.48% in 2004. Conversely, Africa achieved its lowest average malnourishment rate of 17.81% in 2011, whereas Europe hit its lowest average rate of 3.60% in 2016.
>
> In Europe, the largest spike in malnourishment was from 2003 to 2004 at 2.86%. While we cannot be certain, this may be because of the outbreak of conflict occurring in Kosovo, and the ramifications of the Rose Revolution in Georgia. During the same time period, the average malnourishment rate actually decreased in Africa by 0.64%. Interestingly, Europe had a sharp decline in malnourishment from 2006 to 2010, totaling to 6.29%, perhaps suggesting a recovery from the earlier periods of conflict. Africa's average malnourishment rate continually decreased from 2000 to 2011, amounting to 6.33%. These trends underscore a disparity in malnutrition prevalence between the two continents.

## Still open

- The article says 7 Asian countries had too few calories in 2000. The data shows 6.
- One sentence in the political stability section stops partway: "similarly,".
