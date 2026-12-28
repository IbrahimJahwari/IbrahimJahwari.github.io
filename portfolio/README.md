# PP434 portfolio: files and how they fit together

Everything for `portfolio.html` and `DevolutionDashboard.html` lives in this folder.

```
portfolio.html                 the ten coding challenges (root of the site)
DevolutionDashboard.html       CC6, six charts embedded with one JavaScript loop
portfolio/
├── portfolio.css              styles for the two pages, on top of the project page's theme (html.tfl in assets/site.css)
├── portfolio.js               one loop that embeds every chart, plus the spec/data/notebook links under each
├── get_data.py                runs the notebooks and saves their files (see Updating)
├── charts/                    one Vega-Lite spec per chart (cc1_… to cc10_…)
├── data/                      the CSV / GeoJSON files the specs read
│   └── devolution/            the six JSON files saved by the CC6 loop
├── notebooks/                 Colab notebooks (the page links open them straight from GitHub in Colab)
└── images/                    the original chart for CC4
```

## Data sources

| Challenge | Data | Licence |
|---|---|---|
| CC1 | Course chart library (IMF debt; Surfers Against Sewage brand audit) | as published |
| CC2, CC3 | Our World in Data energy data (Ember, Energy Institute) | CC BY 4.0 |
| CC4 | ONS CPI annual rate, series D7G7 | OGL v3.0 |
| CC5 API | NESO Carbon Intensity API, `https://api.carbonintensity.org.uk/generation`, called live | CC BY 4.0 |
| CC5 scraper | GOV.UK National Minimum Wage rates page | OGL v3.0 |
| CC6 | ONS Annual Population Survey via the Nomis API (NM_17_5): long-term sick as % of the economically inactive, 16–64 | OGL v3.0 |
| CC9 (chart b) | ONS Labour Force Survey unemployment rates via the ONS API (YCNN, YCNM, ZSFB, YCNL, YCNI, MGSX) | OGL v3.0 |
| CC7 | NHS England GP registrations; postcodes.io; ONS boundaries; Census 2021 Welsh language | OGL v3.0 |
| CC8 | LSE Growth Lab, AutoCPI (menu photos): London cafes, pubs and bakeries, from the course's Week 8 folder | course data |
| CC9 (chart a), CC10 | Our World in Data CO2 and energy data | CC BY 4.0 |

## Updating

`python3 portfolio/get_data.py` runs the CC5, CC6, CC7 and CC9 (chart b) notebooks, downloads the ONS chart image for CC4, checks the results and saves everything in the right folder. Then commit and push.

* **CC5 API:** nothing to do. The chart calls the API each time the page loads.
* **CC8:** run `notebooks/cc8_autocpi_big_data.ipynb` and put its two CSVs in `portfolio/data/`.
* **CC9 (chart a) and CC10:** re-run `cc9_cc10_owid_data.ipynb` and `cc10_ml_electricity_clusters.ipynb` when Our World in Data updates, and put the CSVs in `portfolio/data/`.
