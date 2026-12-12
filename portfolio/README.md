# PP434 portfolio: files and how they fit together

Everything for `portfolio.html` and `DevolutionDashboard.html` lives in this folder. The project files, `assets/site.css` and the TfL pipeline are not touched.

```
portfolio.html                 the ten coding challenges (root of the site)
DevolutionDashboard.html       CC6, six charts embedded with one JavaScript loop
portfolio/
├── portfolio.css              styles for the two pages (colours and fonts come from assets/site.css)
├── portfolio.js               one loop that embeds every chart, plus the spec/data/notebook links under each
├── charts/                    one Vega-Lite spec per chart (cc1_… to cc10_…)
├── data/                      the CSV / GeoJSON files the specs read
│   └── devolution/            the six JSON files saved by the CC6 loop
├── notebooks/                 Colab notebooks (the page links open them straight from GitHub in Colab)
└── images/                    the original chart for CC4
```

## Data sources

| Challenge | Data | Licence |
|---|---|---|
| CC1 | Course chart library (IMF global debt; Surfers Against Sewage brand audit) | as published |
| CC2, CC3 | Our World in Data energy data (Ember, Energy Institute) | CC BY 4.0 |
| CC4 | ONS CPI annual rate, series D7G7 | OGL v3.0 |
| CC5 API | NESO Carbon Intensity API, `https://api.carbonintensity.org.uk/generation`, called live | CC BY 4.0 |
| CC5 scraper | GOV.UK National Minimum Wage rates page | OGL v3.0 |
| CC6 | ONS Annual Population Survey via the Nomis API (NM_17_5): long-term sick as % of the economically inactive, 16–64 | OGL v3.0 |
| CC9 (chart b) | ONS Labour Force Survey unemployment rates via the ONS API (YCNN, YCNM, ZSFB, YCNL, YCNI, MGSX) | OGL v3.0 |
| CC7 | NHS England GP registrations; postcodes.io; NHS ODS API; ONS boundaries; Census 2021 Welsh language | OGL v3.0 |
| CC8 | AutoCPI (Davies and McEvoy 2024; Davies and Hellings 2025), via the course notebooks | course data |
| CC9 (chart 21), CC10 | Our World in Data CO2 and energy data | CC BY 4.0 |

## Updating

* **CC6:** open `notebooks/cc6_devolution_loop.ipynb` in Colab, run all, and upload the six files in the downloaded `devolution.zip` to `portfolio/data/devolution/`.
* **CC7:** run `notebooks/cc7_gm_gp_practices.ipynb` and upload `cc7_gm_gp_practices.csv` to `portfolio/data/`.
* **CC8:** run `notebooks/cc8_autocpi_big_data.ipynb` (paste in the course loading cell first) and upload its two CSVs to `portfolio/data/`.
* **CC9 / CC10:** re-run `cc9_cc10_owid_data.ipynb` and `cc10_ml_electricity_clusters.ipynb` when Our World in Data updates, and upload the CSVs to `portfolio/data/`.
* **CC5 API:** nothing to do. The chart asks the API for the latest half hour each time the page loads.
