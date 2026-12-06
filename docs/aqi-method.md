# AQI method and limitations

The prototype implements the US EPA PM2.5 NowCast sub-index using hourly means. This is a documented project design choice, not a claim that Albania mandates the US index, and is subject to team agreement. PM2.5 is the only pollutant; the output is not a multi-pollutant AQI.

Method: use the most recent 12 hourly slots, newest first. Require at least two valid observations among the last three hours. Compute a weight `max(0.5, minimum / maximum)` (all-zero case: weight 1), then the weighted mean with exponent equal to actual hour age. Missing slots keep their hour ages and are omitted from both numerator and denominator. Truncate the concentration to one decimal, interpolate in the applicable breakpoint interval, and round half-up to an integer AQI. For above-scale values use the hazardous interval to extrapolate above 500.

PM2.5 concentration breakpoints (µg/m³) and AQI endpoints: 0–9.0→0–50; 9.1–35.4→51–100; 35.5–55.4→101–150; 55.5–125.4→151–200; 125.5–225.4→201–300; 225.5–325.4→301–500.

The dashboard warning rule is an educational policy of AQI > 100. It is not an Albanian/EU legal-limit check. Warnings are displayed locally; no email or Telegram messages are sent. Missing data never becomes zero concentration or a healthy AQI. The persistence forecast is concentration only, not a forecast AQI or early-warning model.

Reference: US EPA, *Technical Assistance Document for the Reporting of Daily Air Quality – the Air Quality Index (AQI)*, May 2026, Table 6 and PM NowCast procedure (printed pp. 14, 16–17), accessed 6 December 2026:
https://document.airnow.gov/technical-assistance-document-for-the-reporting-of-daily-air-quailty.pdf

Implementation: `app/aqi.py`. Verification: `tests/test_demo.py` tests boundaries, rounding, missing time slots, all-zero input and values above 500. This is a small course prototype, not a certified environmental reporting system.
