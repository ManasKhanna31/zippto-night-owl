# Zippto Night Owl

[Interactive dashboard](https://manaskhanna31.github.io/zippto-night-owl/) · [Streamlit in the browser](https://manaskhanna31.github.io/zippto-night-owl/streamlit.html) · [Report](report.pdf) · [One-page CFO memo](memo.pdf) · [12 answers with SQL](answers.md)

Night deliveries lost ₹21.52 each after all enabled shifts. Paid delivery deserves a limited test in Bengaluru and Mumbai. The free offer increased frequency but reduced night contribution before shared costs by ₹12.48 per assigned user.

## Explore

The instant dashboard and Streamlit app use the same anonymized aggregates. Select a city to reveal stores. The lightweight version includes a keyword question box. It handles one metric at a time and prints the matched filters. The Streamlit version runs via [Stlite](https://github.com/whitphx/stlite) and requires a browser that permits WebAssembly and CDN downloads.

## Reproduce

Use Python 3.13. Extract the [v1.1 dataset](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) into a separate directory. Run from the repo root and substitute that directory below.

~~~sh
python -m pip install -r requirements.txt
python build.py ../data
python test_app.py
python -m streamlit run app.py
~~~

To serve the fast version locally, run python -m http.server 8000 and visit http://localhost:8000/. The checked-in cube allows either dashboard to run without raw records. No external AI service receives orders.

## Walkthrough

1. Trace one event through build.py. A Z timestamp becomes IST before classifying orders. The app clock is already local. Canonical cities come from stores. Deduplicate event IDs before removing the refund suffix.
2. Inspect [hourly](city_hour.csv) and [city by band](city_band.csv) economics. The amount columns through adjusted are per-order INR. Fixed is the allocated shift charge. Adjusted reduces the goods base by refunds. Total CM uses the original sheet. The calendar reconciliation includes all enabled shifts.
3. Read [answers.sql](answers.sql) against the in-memory SQLite tables in build.py. Raw contains the original ID and clock, orders contains cleaned delivery IDs, launch contains post-launch deliveries with economics, and assignment retains zero purchasers.
4. Check [experiment.csv](experiment.csv). Rows W1–W8 use the full assigned denominators. Late minus early compares each customer's last four weekly average with their first four. The fee test measures pricing under existing operations. Opening versus closure requires a separate test.
5. Review the report for cleaning counts, uncertainty, demand forecast, repeat behavior and AI limitations. The PDFs are fixed summaries of v1.1. The pipeline regenerates the tables and dashboard data.

The public files contain aggregate measurements and store codes only. The raw dataset remains outside this repository.
