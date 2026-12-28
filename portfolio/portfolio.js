// portfolio.js - embeds every chart on portfolio.html with one loop.
// Each entry: the <div> it goes in, the Vega-Lite spec, the data files it reads and (if any) the Colab notebook that made them.

const GH = { user: "IbrahimJahwari", repo: "IbrahimJahwari.github.io", branch: "main" };
const onGitHub = (path) => `https://github.com/${GH.user}/${GH.repo}/blob/${GH.branch}/${path}`;
const inColab = (path) => `https://colab.research.google.com/github/${GH.user}/${GH.repo}/blob/${GH.branch}/${path}`;

const C = "portfolio/charts/", D = "portfolio/data/", N = "portfolio/notebooks/";

const charts = [
  // CC1 hosting: two charts from the course chart library
  { id: "chart1", spec: C + "cc1_global_debt.json", data: [D + "cc1_global_debt.csv"], ownTitle: true },
  { id: "chart2", spec: C + "cc1_beach_litter.json", data: [D + "cc1_beach_litter.csv"], ownTitle: true },
  // CC2 building
  { id: "chart3", spec: C + "cc2_uk_power_mix.json", data: [D + "cc2_uk_power_mix.csv"] },
  { id: "chart4", spec: C + "cc2_g7_low_carbon.json", data: [D + "cc2_g7_low_carbon.csv"] },
  // CC3 policy debate
  { id: "chart5", spec: C + "cc3_oil_gas_production.json", data: [D + "cc3_uk_oil_gas.csv"] },
  { id: "chart6", spec: C + "cc3_gas_gap.json", data: [D + "cc3_uk_oil_gas.csv"] },
  // CC4 replication
  { id: "chart7", spec: C + "cc4_ons_replica.json", data: [D + "cc4_cpi_d7g7.csv"], ownTitle: true },
  { id: "chart8", spec: C + "cc4_improved.json", data: [D + "cc4_cpi_d7g7.csv"], ownTitle: true },
  // CC5 API (live) and scraper
  { id: "chart9", spec: C + "cc5_api_carbon_generation.json", data: [], live: "https://api.carbonintensity.org.uk/generation" },
  { id: "chart10", spec: C + "cc5_scraper_min_wage.json", data: [D + "cc5_minimum_wage_tidy.csv"], notebook: N + "cc5_scraper_minimum_wage.ipynb" },
  // CC7 maps
  { id: "chart17", spec: C + "cc7_gm_gp_practices_map.json", data: [D + "cc7_gm_gp_practices.csv", D + "cc7_gm_boroughs.geojson"], notebook: N + "cc7_gm_gp_practices.ipynb", needsRun: true },
  { id: "chart18", spec: C + "cc7_wales_choropleth.json", data: [D + "cc7_wales_boundaries.geojson", D + "cc7_wales_welsh_speakers.csv"] },
  // CC8 big data (AutoCPI menu prices)
  { id: "chart19", spec: C + "cc8_category_index.json", data: [D + "cc8_category_index.csv"], notebook: N + "cc8_autocpi_big_data.ipynb" },
  { id: "chart20", spec: C + "cc8_price_changes.json", data: [D + "cc8_price_changes.csv"], notebook: N + "cc8_autocpi_big_data.ipynb" },
  // CC9 interactive
  { id: "chart21", spec: C + "cc9_bubble_year_slider.json", data: [D + "cc9_co2_gdp_by_year.csv"], notebook: N + "cc9_cc10_owid_data.ipynb" },
  { id: "chart22", spec: C + "cc9_unemployment_brush.json", data: [D + "cc9_unemployment_long.csv"], notebook: N + "cc9_ons_unemployment_download.ipynb" },
  // CC10 advanced analysis and machine learning
  { id: "chart23", spec: C + "cc10_decoupling_regression.json", data: [D + "cc10_decoupling_2005_2022.csv"], notebook: N + "cc9_cc10_owid_data.ipynb" },
  { id: "chart24", spec: C + "cc10_ml_pca_clusters.json", data: [D + "cc10_ml_clusters.csv"], notebook: N + "cc10_ml_electricity_clusters.ipynb" },
  { id: "chart25", spec: C + "cc10_ml_cluster_profiles.json", data: [D + "cc10_ml_profiles.csv"], notebook: N + "cc10_ml_electricity_clusters.ipynb" }
];

// Specs are written at a fixed pixel width. On a narrow screen, redraw the chart narrower instead of
// shrinking the drawing, so tooltips, legends and brushes still line up with the pointer.
const AXIS_AND_LEGEND_ROOM = 130;
function narrowTo(spec, maxWidth) {
  if (typeof spec.width === "number" && spec.width > maxWidth) spec.width = Math.max(240, maxWidth);
  (spec.vconcat || []).forEach(view => narrowTo(view, maxWidth));
  return spec;
}

// As on the project page, a chart's title sits beside its badge as a heading, so take it out of the drawing.
// The spec file keeps its title, for the Vega editor.
function useHeading(spec, el) {
  if (!spec.title) return;
  const figure = el.closest("figure");
  figure.querySelector(".ptitle span:last-child").textContent = spec.title.text;
  figure.querySelector(".sub").textContent = [].concat(spec.title.subtitle || []).filter(Boolean).join(" ");
  delete spec.title;
}

// Vega measures text as it draws, so give the web fonts a moment to arrive first
const fontsReady = Promise.race([
  Promise.all(["17px 'Hammersmith One'", "12px 'Atkinson Hyperlegible'"].map(f => document.fonts.load(f))),
  new Promise(done => setTimeout(done, 2500))
]).catch(() => {});

// Links under each chart: the spec and data on GitHub, the notebook in Colab, and the spec itself.
function addMeta(chart) {
  const box = document.getElementById(chart.id);
  const meta = document.createElement("p");
  meta.className = "meta";
  const links = [`<a href="${onGitHub(chart.spec)}">Spec: ${chart.spec.split("/").pop()}</a>`];
  chart.data.forEach(d => links.push(`<a href="${onGitHub(d)}">Data: ${d.split("/").pop()}</a>`));
  if (chart.live) links.push(`<a href="${chart.live}">Live API call</a>`);
  if (chart.notebook) links.push(`<a href="${inColab(chart.notebook)}">Open the notebook in Colab</a>`);
  meta.innerHTML = links.join("");
  const code = document.createElement("details");
  code.className = "code";
  code.innerHTML = "<summary>Show the Vega-Lite code</summary><pre><code>Loading…</code></pre>";
  code.addEventListener("toggle", () => {
    if (!code.open || code.dataset.done) return;
    fetch(chart.spec).then(r => r.text()).then(t => {
      code.querySelector("code").textContent = t.length > 60000 ? t.slice(0, 60000) + "\n…" : t;
      code.dataset.done = "1";
    });
  });
  box.after(meta, code);
}

// Vega draws an empty chart if a data file is missing, so check first where that can happen:
// a file its notebook has not made yet, and the live API.
function checkData(chart) {
  if (chart.needsRun) return fetch(chart.data[0], { method: "HEAD" }).then(r => r.ok);
  if (chart.live) return fetch(chart.live).then(r => r.ok).catch(() => false);
  return Promise.resolve(true);
}

function showMissing(chart) {
  document.getElementById(chart.id).innerHTML = chart.needsRun
    ? `<p class="missing">This chart reads <code>${chart.data[0]}</code>, which its notebook creates. Run the notebook in Colab (link below), then upload the file to <code>portfolio/data/</code>.</p>`
    : `<p class="missing">The Carbon Intensity API did not answer just now. Reload the page to try again, or open the <a href="${chart.live}">API call</a> directly.</p>`;
}

charts.forEach(chart => {
  const el = document.getElementById(chart.id);
  if (!el) return;
  addMeta(chart);
  checkData(chart).then(ok => ok ? embed(chart, el) : showMissing(chart));
});

function embed(chart, el) {
  Promise.all([fetch(chart.spec).then(r => r.json()), fontsReady])
    .then(([spec]) => {
      if (!chart.ownTitle) useHeading(spec, el);
      return vegaEmbed("#" + chart.id, narrowTo(spec, el.clientWidth - AXIS_AND_LEGEND_ROOM),
                       { renderer: "svg", actions: { export: true, source: false, compiled: false, editor: true } });
    })
    .catch(err => {
      el.innerHTML = `<p class="missing">This chart could not load (${err.message}). Check that <code>${chart.spec}</code> and its data are in the repository.</p>`;
    });
}

// CC5: show the raw JSON the API returns, fetched live
const showRaw = document.getElementById("show-response");
if (showRaw) {
  showRaw.addEventListener("click", () => {
    const out = document.getElementById("api-response");
    out.hidden = false;
    out.textContent = "Calling the API…";
    fetch(showRaw.dataset.url)
      .then(r => r.json())
      .then(j => { out.textContent = JSON.stringify(j, null, 2); })
      .catch(e => { out.textContent = "The API did not answer: " + e.message; });
  });
}
