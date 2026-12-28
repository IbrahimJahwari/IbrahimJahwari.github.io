"""Refresh the portfolio's data: run the notebooks and put the files they make where the charts look for them.

    python3 portfolio/get_data.py

The packages go in their own environment (~/.pp434_env), so nothing else on the computer changes.
If a notebook fails, or its output looks wrong, the files already in the repository are left alone.
"""
import json, os, shutil, subprocess, sys, tempfile, venv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = Path.home() / ".pp434_env"
PACKAGES = ["pandas", "requests", "lxml", "nbclient", "nbformat", "ipykernel"]

# ---------------------------------------------------------------- set up the environment once, then restart inside it
def has_packages(python):
    return python.exists() and subprocess.run([str(python), "-c", "import " + ", ".join(PACKAGES)], capture_output=True).returncode == 0

if "--ready" not in sys.argv:
    python = ENV / "bin" / "python"
    if not has_packages(python):
        print("First run: setting up (this downloads a few packages)...", flush=True)
        try:
            venv.create(ENV, with_pip=True, clear=True)
            subprocess.run([str(python), "-m", "pip", "install", "-q", "--disable-pip-version-check", *PACKAGES], check=True)
        except (subprocess.CalledProcessError, OSError) as error:
            python = Path(sys.executable)       # use this Python instead, if it already has everything
            if not has_packages(python):
                sys.exit(f"Could not set up: {error}")
    prefix = subprocess.run([str(python), "-c", "import sys; print(sys.prefix)"], capture_output=True, text=True).stdout.strip()
    settings = {**os.environ, "JUPYTER_PATH": str(Path(prefix) / "share" / "jupyter"), "PYTHONWARNINGS": "ignore"}
    sys.exit(subprocess.run([str(python), str(Path(__file__).resolve()), "--ready"], env=settings).returncode)

import nbformat
import pandas as pd
import requests
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

AREAS = ["scotland", "wales", "northern_ireland", "england", "london", "united_kingdom"]


# ---------------------------------------------------------------- checks: each returns a one-line summary or raises
def check_wage(folder):
    d = pd.read_csv(folder / "cc5_minimum_wage_tidy.csv")
    assert {"year", "band", "rate_gbp", "nlw_age", "status"} <= set(d.columns), "columns are missing"
    assert d["band"].nunique() == 5 and len(d) >= 30, f"only {len(d)} rates found"
    assert d["rate_gbp"].between(3, 30).all(), "a rate is out of range"
    return f"{len(d)} rates, {d['year'].min()} to {d['year'].max()}"

def check_devolution(folder):
    latest = []
    for area in AREAS:
        rows = json.loads((folder / "devolution" / f"{area}.json").read_text())["data"]
        assert len(rows) >= 40, f"{area} has only {len(rows)} periods"
        assert all(5 < r["value"] < 60 for r in rows), f"{area} has a value out of range"
        latest.append(rows[-1]["period"])
    return f"6 areas, latest {max(latest, key=lambda p: p[-4:] + p)}"

def check_gps(folder):
    d = pd.read_csv(folder / "cc7_gm_gp_practices.csv")
    assert d["borough"].nunique() == 10, f"only {d['borough'].nunique()} boroughs"
    assert len(d) >= 250, f"only {len(d)} practices"
    assert d["lat"].between(53.2, 53.8).all() and d["long"].between(-2.8, -1.8).all(), "a practice is outside the area"
    return f"{len(d)} practices"

def check_unemployment(folder):
    d = pd.read_csv(folder / "cc9_unemployment_long.csv")
    assert d["area"].nunique() == 6 and len(d) >= 400, f"only {len(d)} rows"
    assert d["rate"].between(0, 20).all(), "a rate is out of range"
    return f"6 areas, to {d.sort_values('date')['quarter'].iloc[-1]}"


# ---------------------------------------------------------------- label, notebook, {file it makes: folder it goes in}, check
JOBS = [
    ("CC5 minimum wage", "cc5_scraper_minimum_wage", {"cc5_minimum_wage_tidy.csv": "data"}, check_wage),
    ("CC6 long-term sickness", "cc6_devolution_loop", {f"devolution/{a}.json": "data/devolution" for a in AREAS}, check_devolution),
    ("CC7 GP practices", "cc7_gm_gp_practices", {"cc7_gm_gp_practices.csv": "data"}, check_gps),
    ("CC9 unemployment", "cc9_ons_unemployment_download", {"cc9_unemployment_long.csv": "data"}, check_unemployment),
]

def run(notebook, outputs, check):
    path = HERE / "notebooks" / f"{notebook}.ipynb"
    nb = nbformat.read(path, as_version=4)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        NotebookClient(nb, timeout=900, kernel_name="python3", record_timing=False,
                       extra_arguments=["--IPKernelApp.log_level=40"],      # errors only
                       resources={"metadata": {"path": tmp}}).execute()
        summary = check(folder)
        for made, goes_in in outputs.items():
            (HERE / goes_in).mkdir(parents=True, exist_ok=True)
            shutil.copy(folder / made, HERE / goes_in / Path(made).name)
    nbformat.write(nb, path)          # keep the results in the notebook, so they show when it opens in Colab
    return summary

def original_chart():
    url = "https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/d7g7/mm23/linechartimage"
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (PP434 coursework, LSE)"}, timeout=60)
    r.raise_for_status()
    assert r.headers.get("content-type", "").startswith("image/") and len(r.content) > 2000, "ONS did not send an image"
    (HERE / "images").mkdir(exist_ok=True)
    (HERE / "images" / "cc4_ons_original.png").write_bytes(r.content)
    return f"{len(r.content) // 1024} KB"

def reason(error):
    text = f"{error.ename}: {error.evalue}" if isinstance(error, CellExecutionError) else f"{type(error).__name__}: {error}"
    return " ".join(text.split())[:300]

if __name__ == "__main__":
    print()
    failed = 0
    steps = [("CC4 original chart", original_chart)]
    steps += [(label, lambda n=n, o=o, c=c: run(n, o, c)) for label, n, o, c in JOBS]
    for label, step in steps:
        print(f"  {label:24s}", end="", flush=True)
        try:
            print("OK      ", step(), flush=True)
        except Exception as error:
            failed += 1
            print("FAILED  ", reason(error), flush=True)
    print("\nAll five worked." if not failed else f"\n{failed} of {len(steps)} failed. The files already in the repository were not changed for those.")
