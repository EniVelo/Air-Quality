# Tirana Air — T5-C December checkpoint

**Eni Velo & Era Dallashi · 9 December 2026 progress report and live demo.**

Local prototype: deterministic synthetic hourly readings → Python NowCast calculation → FastAPI → coordinate map, history and warning feed. Forecasts are explicitly labelled persistence stubs. This is not live Tirana air-quality data. All six stations and their concentrations are fictional.

## Start the demo

From this directory, run:

```sh
./run_demo.sh
```

Open http://127.0.0.1:8000 for the dashboard; API documentation is at `/docs`. The dashboard uses synthetic data and is served from `app/static/`. The command generates the repeatable sample data and runs FastAPI on loopback only. Python 3.10+ is required. On first run it creates `.venv` and installs dependencies (internet required); later starts work offline. Stop with Ctrl+C. Keep a single server worker because the replay state is in memory.

If `.venv` exists but dependencies are missing, run `.venv/bin/python -m pip install -r requirements.lock.txt`. The lockfile records the environment used for the measurements.

## Demonstrate

1. Reset: start at 1 December 23:00 UTC with 24 hours of history.
2. Select stations using the buttons below the coordinate map. Inspect PM2.5, AQI, history and the clearly labelled forecast stub.
3. Click Next hour six times (or Play replay) to reach 2 December 05:00 UTC. Pollution warnings appear; Lapraka has insufficient recent observations and its AQI becomes unavailable.
4. Inspect `http://127.0.0.1:8000/docs` or open `/api/current`, `/api/warnings`, `/api/metrics` in the browser.
5. Continue replay until Lapraka recovers; explain the missing-data rule and simulated time. Reset after rehearsal.

The offline map is an illustrative street-and-block schematic with synthetic station positions; it is not a navigational basemap or a live map. No external map tiles, credentials, cloud services or messages are required. Backend warnings use AQI > 100 as a demo rule, not a legal exceedance threshold. See `docs/aqi-method.md`.

## Verify and regenerate evidence

```sh
.venv/bin/python -m unittest discover -s tests -v
# With the server already running (this resets the demo):
.venv/bin/python scripts/measure.py
.venv/bin/python scripts/build_report.py
```

`evidence/measurements.json` contains 100 sequential local HTTP timings and raw samples. These are small-sample latency measurements, not scale/throughput or production freshness claims. `evidence/tests.txt` captures the latest automated test run. `evidence/openapi.json` is the API schema snapshot. `requirements.lock.txt` records exact installed dependencies.

## Before submission

Read `docs/demo-guide.md` and `docs/before-submission.md`. The two-page PDF is an honest **draft**, because Git records have been linked, but individual hours and personal coding effort still need confirmation. Update `reports/report-inputs.json`, then rebuild the PDF. Do not submit placeholders or claim AI-written code as independently authored work. Both students must understand the implementation, make meaningful code contributions under their own Git accounts, and record them.

Submit the final PDF in `reports/` in your shared repository AND on the course platform before the 9 December demo. Coordinate the presentation time with the lecturer. No course-platform submission or messages have been sent.

## Scope and outstanding work

Implemented now: repeatable sample generator, PM2.5 NowCast function, API, manual/automatic replay, station coordinate map, history, local warning feed, synthetic persistence forecast, completeness/simulated age metrics, tests and checkpoint report.

Pending: real observation data and trained forecasts, Spark Structured Streaming and district aggregation, real ingestion-delay and forecast-error evaluation, Azure, external notifications, CAMS fallback and daily retraining. These final-stage features are deliberately not represented as completed in this December checkpoint.

The prototype currently operates independently. The sample JSON is loaded at startup; it is not a live upstream adapter. The prototype has no authentication and must remain local; demo-control endpoints mutate one shared replay state.

## Dashboard

The dashboard assets (`index.html`, `style.css`, `app.js`, `tirana-map.svg`) are in `app/static/`; FastAPI serves the dashboard at `/` and the API documentation at `/docs`. Review and understand the implementation before committing it using your own account. Preserve the AI-assistance disclosure; the identity of the person uploading is not evidence of original code authorship.
