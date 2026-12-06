# Live demo guide — 9 December 2026

The assignment gives 10 minutes PER TOPIC for this checkpoint. Confirm your allotted time with the lecturer; the following is a suggested 4-minute T5-C segment, not a new course requirement. Both Eni and Era must attend and answer questions.

## Before entering the lab

Start with `./run_demo.sh`; open http://127.0.0.1:8000 and the API docs. Check that both laptops can run the environment if possible. Keep the PDF, `evidence/measurements.json`, tests and API schema accessible. No network is needed after dependencies are installed. Screenshot evidence can support the report but does not replace running software.

## Suggested narration and actions

0:00–0:30 — Explain the boundary: "Our component is the public-facing air-quality service. We currently demonstrate fictional Tirana data. The current prototype runs independently with synthetic observations and a persistence forecast stub."

0:30–1:20 — Reset, select Centre and Kinostudio. Explain that marker colours reflect a PM2.5 NowCast sub-index, using a weighted 12-hour history. Point to current hourly concentration, AQI and history. The schematic Tirana map runs offline and does not claim to show real monitoring locations.

1:20–2:10 — Click Next hour six times to 2 December 05:00 UTC. Show warning feed and select Lapraka. Explain missing readings: fewer than two valid observations in the latest three hours makes AQI unavailable, not zero. The persisted stub forecast also becomes unavailable when the current reading is missing. Replay resumes until readings recover.

2:10–2:50 — Open `/api/current`, `/api/warnings` and `/api/metrics` or use `/docs`. Explain the response fields and synthetic source. Show the measured HTTP p50/p95 in the evidence file. Explicitly say "100 sequential local requests on six stations; not a scale test."

2:50–3:30 — Explain the local input fields: station ID, UTC timestamp, hourly PM2.5 concentration and missing-value flags. Show the generator and explain how synthetic data supports a repeatable demo.

3:30–4:00 — Show status and next tasks. Be clear that Python replay is the checkpoint prototype, while Spark, district aggregation, cloud operations and the trained forecasting model remain unfinished.

## Questions both students should practise

- Why do you need a 12-hour window rather than mapping one raw reading directly to AQI?
- What happens when a station stops sending readings? Why are missing hours preserved?
- What is synthetic here? What does the forecast stub actually do?
- What input fields does the API use, and how are units and missing readings represented?
- What does your latency measurement include and what can it not prove?
- Which code did each of you personally implement or change? Show the commits.
- Which AI tools helped, and how did you verify their output?

Suggested speaking split, subject to your agreement: Eni explains API/data flow and measurements; Era explains dashboard, outage behaviour and next steps. This does not claim past contributions.
