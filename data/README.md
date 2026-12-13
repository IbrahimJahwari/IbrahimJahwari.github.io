# Data dictionary

All data lives on the **`data` branch** of this repository (`git checkout data`, or browse it on GitHub), not on `main`:

```
raw/YYYY-MM-DD/*.csv      one folder per day (UTC), one CSV per source, one row per item per collection run
raw/reference/*           files built once or monthly (station list, typical profiles, disruption texts)
processed/*.json          small files built daily by code/build.py from all the raw files (the live version)
processed/waits/<naptan>.json   one file per station
processed/static/...      the same files built from the raw files up to 12 Dec 2026 (the frozen version the write-up describes)
```

project.html shows the frozen version unless its address has `?live` (the switch under the page title). `build.yml` builds both every
day with the same code (`BUILD_END=2026-12-12 BUILD_OUT=processed/static` for the frozen one). A file whose content has not changed is
not rewritten, so the frozen files only change when the code does.

Times: `run_utc` is when a collection run started (about every 15 minutes, from Fri 30 Oct 2026 05:51 UTC; four test runs on 29 Oct).
The build assigns each run to the nearest 15 minutes on the London clock (a "slot") and uses the earlier run if two fall in one slot.

## Raw tables (`raw/YYYY-MM-DD/`)

| File | Columns | Notes |
|---|---|---|
| `crowding.csv` | `run_utc, naptan, data_available, pct_baseline, obs_utc, obs_local, error` | `pct_baseline` is TfL's live crowding index (API field percentageOfBaseline, endpoint `/crowding/{naptan}/Live`): how busy the station is as a proportion of the busiest it has been since data collection began (July 2019). Usually 0 to 1, can exceed 1. Wi-Fi based. Not comparable between stations. 17 of 270 stations never report. |
| `line_supply.csv` | `run_utc, line_id, direction, n_predictions, n_vehicles, n_stations` | From each line's Arrivals feed. `n_vehicles` = distinct trains with a live arrival prediction (close to trains running). The build uses the rows with `direction = all`. |
| `line_status.csv` | `run_utc, line_id, mode, status_index, severity, description, reason` | TfL line status. `severity` is TfL's status code (see below); `reason` is TfL's text. |
| `station_disruptions.csv` | `run_utc, atco_code, type, appearance, from_date, to_date, lines, text_id` | Station closures and exit-only periods. `appearance` is RealTime or PlannedWork. `text_id` points to `disruption_texts.csv`. |
| `lifts.csv` | `run_utc, station_id, lift_ids, n_lifts_out, message` | Lifts reported out of service (only lifts that are out are listed). |
| `station_supply.csv` | `run_utc, naptan, line_id, direction, trains_next_15m, next_arrival_s` | Trains predicted at a station by line and direction. Stored hourly until 4 Nov 2026 about 18:30 UTC, every run after that. |
| `collection_log.csv` | `run_utc, source, ok, http_status, n_items, n_errors, seconds, note` | What each call returned. |

## Reference files (`raw/reference/`)

| File | Columns |
|---|---|
| `stations.csv` | `naptan, name, hub_code, lat, lon, lines, lifts, has_typical` (the 270 Underground stations with a `940GZZLU` id, plus Nine Elms and Battersea Power Station, `940GZZNEUGST` and `940GZZBPSUST`, once the reference workflow has been run since 10 Nov 2026; `lines` is semicolon-separated; the Metropolitan line is not listed at Willesden Green or Neasden, where its trains do not stop) |
| `disruption_texts.csv` | `text_id, first_seen_utc, description, additional_information` |
| `typical_crowding.csv.gz` | `naptan, day, time_band, pct_baseline` (TfL's own typical profile; used only to judge exact-zero readings, see Definitions) |
| `routes.json` | `{line: {direction: [[naptan, ...], ...]}}`: the ordered stops of every route, from TfL's Route/Sequence, written by `code/fetch_routes.py` in the build workflow (may be absent) |

## Processed files (`processed/`), and which plot uses them

Tables are `{"cols": [...], "rows": [[...], ...]}`; matrices are base64 int8 (`-128` = missing).

| File | What it holds | Used by |
|---|---|---|
| `system.json` | The whole network, one row per 15-minute slot (crowding, trains, status), plus one row per day | The status line at the top of the page (no plot reads it now) |
| `lines.json` | One row per line per hour: crowding, trains, frequency, worst status | None now (Plot 1 uses `lines15.json`) |
| `lines15.json` | The whole network (`all`) and every line, every 15 minutes from 05:00 to 23:45, one row per complete day: `c` crowding index (%), `tr` trains with a live prediction; `dates` lists the complete days and `skipped` the others; `null` = no reading | Plot 1 (Measure: crowding or supply) |
| `stations.json` | Per station: average crowding index by window (`wk` Mon-Fri 06-22, `am` 07-10, `mid` 11-15, `pm` 16-19, `sat`, `sun` 08-20), `n` readings, and weekday-morning measures | Plot 3 |
| `typical.json` | Median crowding per station, weekday x quarter-hour (complete days); `tn` holds the number of days behind each cell | Plot 2 |
| `typical_supply.json` | Median trains per hour per station, weekday x quarter-hour; `tpn` holds the number of days behind each cell | Plot 2 |
| `waits/<naptan>.json` | Waits at one station by line, direction and day group (weekdays, weekend, each weekday), 72 15-minute bins from 06:00; per bin `n` days, band bounds `a` and `b`, median `m`, single-day values `v`; plus `towards` (direction labels) | Plot 4 |
| `strain.json` | Per station and per line: hours per week supply-led, demand-led, both | None now (the strain map was removed on 13 Dec 2026) |
| `strained.json` | The five most strained, distinct moments per line and period, with what was going on; thresholds | None now (Appendix A was removed on 12 Dec 2026) |
| `moments.json` | Every station, line and quarter-hour from 06:00 to 22:00: crowding and usual crowding, trains and usual trains (one byte each), line status and closures as runs, and each line's routes | Plot 6 (`strained-moments.html`) |
| `events.json` | Every line disruption and station closure with crowding and trains from 15 minutes before to 3 hours after (an event still needs good service for the hour before it and an hour of data after its start) | Plot 5 |
| `cleaning.json` | Per day: crowding readings, exact zeros treated as missing (`removed`), zeros kept because the station is normally quiet then (`kept_quiet`) or was closed (`kept_closed`), the most zeros removed in one quarter-hour, quarter-hours dropped as feed glitches (`glitch_qh`) and the other readings dropped with them (`glitch_readings`); totals; and the list of every dropped quarter-hour (`glitch_quarter_hours`) | No plot: the record of the cleaning |
| `weekly.json`, `recent.json`, `reliability.json`, `closures.json`, `controls.json`, `lifts.json` | Typical week, last 7 days, disruption hours by reason, closure hours by cause, closures by cause and time, lift outages | built daily, not used by a current plot |

## Definitions (also in the docstring of `code/build.py`)

- **Complete day**: at least 56 of the 64 quarter-hours between 06:00 and 22:00 have a network crowding value or were dropped as a feed glitch (see below).
- **Masked readings**: a station's crowding is left out while it is closed or exit-only, or while all its lines are suspended or closed.
- **Exact zeros**: a crowding reading of exactly 0.0 is treated as missing when TfL's own typical value for that station, weekday and quarter-hour is at least 3% of record, or, where TfL gives no typical value, when it falls between 06:00 and 22:59 London time. From 18 Nov 2026 TfL's feed returned bursts of exact zeros at open stations, mostly at the peaks. Zeros overnight and at quiet stations are real and are kept, as are zeros while a station is closed or all its lines are suspended. Applied in `code/build.py` before anything else is computed (the usual included) and in `code/process.py` for the status page; the raw files are not changed. Counts are in `processed/cleaning.json`.
- **Feed glitches**: a quarter-hour between 06:00 and 22:59 is dropped for every station (crowding only; trains are kept) when 10 or more stations give a faulty exact zero, or 20 or more stations answer than in a normal quarter-hour of that day (the median for the day's daytime quarter-hours: stations that report nothing all day reappear during the glitches). In those quarter-hours the readings that are not zero are also wrong, about 15% below each station's own level on clean days, so removing the zeros alone leaves a dip. The rule flags one quarter-hour before 18 Nov 2026 (9 Nov 09:00) and about a fifth of daytime quarter-hours from 18 Nov, mostly at the peaks; the quarter-hours either side of a glitch read normally. A dropped quarter-hour does not count against a complete day. Every dropped quarter-hour is listed in `processed/cleaning.json`.
- **Usual**: a station's median in the same quarter-hour and the 15 minutes either side, on other days of the same type (Monday to Thursday, Friday, Saturday or Sunday: Fridays are compared with other Fridays since 8 Nov 2026 because they are shaped differently from Monday to Thursday); needs 2 other days of the type, so Saturdays and Sundays fill in from the third weekend (14-15 Nov) and Fridays from the third Friday (13 Nov).
- **Deviation**: (reading minus usual) / max(usual, 8), divided by the station's own spread for that time band (1.4826 x median absolute deviation; capped at plus or minus 6).
- **Supply against usual**: a line's trains against the median for the same hour and day type with disrupted hours left out; a station takes the mean over its lines.
- **Line status classes**: 0 good, 1 minor delays, 2 severe delays or reduced service, 3 part suspended or part closed, 4 suspended or closed, 5 closed for the night. TfL codes: 10, 18, 19 good; 9 minor delays; 6, 7 severe or reduced; 3, 5 part; 2, 4 suspended or closed; 20 closed for the night. Planned works = TfL codes 4 and 5.
- **Disruption reasons** (from TfL's text, by keyword): planned works; signal, track or power fault; train fault or cancellation; customer incident; knock-on from an earlier incident; other or not stated.
- **Closure causes** (from TfL's text): overcrowding control, staff unavailable, fire alert, equipment fault, lift fault, planned works.
