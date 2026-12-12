"""process.py - turn the latest raw snapshot into small files the website can load.

Standard library only, so the GitHub Action needs no extra installs. Writes to $DATA_DIR/processed/:
    status.json      pipeline heartbeat (latest run, stations reporting, failures)
    map_latest.json  one record per station: live crowding, TfL's typical value for the same
                     weekday and 15-minute band, and the difference (live minus typical)

Exact zeros: a reading of exactly 0.0 is set aside as a feed fault when TfL's typical value for that station, weekday and
15-minute band is at least 3% of record, or, where TfL gives no typical value, when it falls between 06:00 and 22:59 London
time; it is then not counted as reporting. Zeros overnight and at quiet stations are real and count as reporting.
Feed glitch: the latest run is flagged when 10 or more stations give such a zero, or 20 or more stations answer than in the
median run of the day (stations that report nothing all day reappear during the glitches). code/build.py drops those
quarter-hours. Both rules are kept in step with ZERO_TYPICAL_MIN, ZERO_HOURS, GLITCH_ZEROS and GLITCH_JUMP in code/build.py;
the raw files are not changed.
"""
import argparse
import csv
import gzip
import json
import os
import re
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("DATA_DIR") or ROOT / "_data")
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
ZERO_TYPICAL_MIN = 0.03     # TfL's index is a share of record here (build.py works in percent: 3)
ZERO_HOURS = (6, 23)        # where TfL has no typical value: zeros from 06:00 to 22:59 London time are faults
GLITCH_ZEROS, GLITCH_JUMP = 10, 20


def read(path):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def band_label(local_str):
    """'2026-10-30 09:07:00' -> ('Fri', '09:00-09:15'), matching TfL's typical-profile labels."""
    t = datetime.strptime(local_str[:16], "%Y-%m-%d %H:%M")
    start = t.hour * 60 + t.minute // 15 * 15
    end = (start + 15) % (24 * 60)
    fmt = lambda m: f"{m // 60:02d}:{m % 60:02d}"
    return DAYS[t.weekday()], f"{fmt(start)}-{fmt(end)}"


def load_typical(raw):
    path = raw / "reference" / "typical_crowding.csv.gz"
    typical = {}
    if path.exists():
        with gzip.open(path, "rt", newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["pct_baseline"] != "":
                    typical[(r["naptan"], r["day"], r["time_band"])] = float(r["pct_baseline"])
    return typical


def to_float(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def zero_fault(row, typical):
    """True when a reading is exactly 0.0 at a time the station is normally in use (see the module docstring)."""
    if to_float(row["pct_baseline"]) != 0 or not row.get("obs_local"):
        return False
    d, b = band_label(row["obs_local"])
    typ = typical.get((row["naptan"], d, b))
    if typ is not None:
        return typ >= ZERO_TYPICAL_MIN
    hour = int(row["obs_local"][11:13])
    return ZERO_HOURS[0] <= hour < ZERO_HOURS[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(DATA / "raw"))
    ap.add_argument("--out", default=str(DATA / "processed"))
    args = ap.parse_args()
    raw, out = Path(args.raw), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    days = sorted(d for d in raw.iterdir() if d.is_dir() and re.fullmatch(r"\d{4}-\d{2}-\d{2}", d.name))
    status = {"generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    map_out = {"generated_utc": status["generated_utc"], "stations": []}
    if days:
        day = days[-1]
        log = read(day / "collection_log.csv")
        runs = sorted({r["run_utc"] for r in log})
        if runs:
            latest = runs[-1]
            # keyed by station, so a manual run in the same minute as a scheduled one is not double counted
            rows_today = read(day / "crowding.csv")
            crowd = {r["naptan"]: r for r in rows_today if r["run_utc"] == latest}
            typical = load_typical(raw)
            answered = [r for r in crowd.values() if r["data_available"] == "True" and to_float(r["pct_baseline"]) is not None]
            faults = {r["naptan"] for r in answered if zero_fault(r, typical)}
            with_data = [r for r in answered if r["naptan"] not in faults]
            vals = [float(r["pct_baseline"]) for r in with_data]
            per_run = {}
            for r in rows_today:
                if r["data_available"] == "True" and to_float(r["pct_baseline"]) is not None:
                    per_run.setdefault(r["run_utc"], set()).add(r["naptan"])
            usual_n = statistics.median(len(v) for v in per_run.values()) if len(per_run) >= 4 else None
            glitch = len(faults) >= GLITCH_ZEROS or (usual_n is not None and len(answered) - usual_n >= GLITCH_JUMP)
            lines = [r for r in read(day / "line_status.csv")
                     if r["run_utc"] == latest and r["severity"] not in ("10", "18")]
            lifts = [r for r in read(day / "lifts.csv") if r["run_utc"] == latest]
            status.update({
                "latest_run_utc": latest,
                "latest_observation_utc": max((r["obs_utc"] for r in with_data), default=""),
                "runs_today": len(runs),
                "stations_total": len(crowd),
                "stations_with_data": len(with_data),
                "zero_readings_set_aside": len(faults),
                "feed_glitch": glitch,
                "median_crowding": round(statistics.median(vals), 3) if vals else None,
                "lines_not_good_service": sorted({r["line_id"] for r in lines}),
                "stations_with_lift_out": len({r["station_id"] for r in lifts}),
                "failed_source_calls_today": sum(1 for r in log if r["ok"] == "False"),
            })

            # ---- map: live vs TfL's typical value for the same weekday and 15-minute band
            map_out["run_utc"] = latest
            for s in read(raw / "reference" / "stations.csv"):
                c = crowd.get(s["naptan"])
                live = to_float(c["pct_baseline"]) if c and c["data_available"] == "True" and s["naptan"] not in faults else None
                typ = excess = None
                obs = c["obs_utc"] if c else ""
                if live is not None and c["obs_local"]:
                    d, b = band_label(c["obs_local"])
                    typ = typical.get((s["naptan"], d, b))
                    if typ is not None:
                        excess = round(live - typ, 4)
                map_out["stations"].append({
                    "id": s["naptan"], "name": s["name"], "lat": to_float(s["lat"]), "lon": to_float(s["lon"]),
                    "lines": s["lines"].split(";"), "lifts": to_float(s["lifts"]),
                    "live": None if live is None else round(live, 4), "typical": typ,
                    "excess": excess, "obs_utc": obs,
                })
    (out / "status.json").write_text(json.dumps(status, indent=1))
    (out / "map_latest.json").write_text(json.dumps(map_out, separators=(",", ":")))
    print("wrote", out / "status.json", "and", out / "map_latest.json", f"({len(map_out['stations'])} stations)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
