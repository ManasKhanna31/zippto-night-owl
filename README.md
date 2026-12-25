# Zippto Night Owl

[Interactive dashboard](https://manaskhanna31.github.io/zippto-night-owl/) · [Streamlit in the browser](https://manaskhanna31.github.io/zippto-night-owl/streamlit.html) · [Report](report.pdf) · [One-page CFO memo](memo.pdf) · [12 answers with SQL](answers.md)

**Restore the ₹25 night fee and review staffing city by city.** The 29,343 night deliveries cost ₹6.32 lakh in contribution. Free delivery raised frequency 14.86% but increased pre-fee contribution by only ₹3.78 per assigned customer against ₹16.25 of foregone fees.

| Market | Observed night CM | Modeled CM if everyone pays | 95% interval for paid CM |
|---|---:|---:|---:|
| Bengaluru | −₹17,816 | +₹75,430 | ₹42,433 to ₹108,427 |
| Mumbai | −₹84,422 | −₹6,086 | −₹36,899 to ₹24,728 |
| Hyderabad | −₹263,896 | −₹210,871 | −₹234,934 to −₹186,808 |
| Gurugram | −₹265,380 | −₹226,502 | −₹249,830 to −₹203,174 |

The [policy model](policy.py) applies each city's control demand and variable contribution per assigned user to the full city population and subtracts every shift once. [Results](policy.csv) assume unchanged operations and no interference between users. The pricing slider shows why closing can worsen a loss when payroll is committed.

**Growth has a point.** Free users were 1.44 percentage points more likely to order in both halves of the trial. The randomized test ends with the promotion, leaving subsequent retention unknown. The [customer bootstrap](bootstrap.csv) checks both frequency and contribution using 2,000 draws.

## Explore

Open **Pricing decision** in Streamlit and switch Hyderabad between 50% and 75% avoidable staffing cost. The recommended action changes. **Experiment** shows the week-by-week decline and **Audit & SQL** exposes all twelve calculations. **Ask the data** uses a local keyword parser with four recent prompts. Try “Mumbai night free vs control by week”. Check the returned labels because unrecognized filters can be ignored.


The instant dashboard and Streamlit app use the same anonymized aggregates. Select a city to reveal stores. The lightweight version includes a keyword question box. It handles one metric at a time and prints the matched filters. The Streamlit version runs via [Stlite](https://github.com/whitphx/stlite) and requires a browser that permits WebAssembly and CDN downloads.

## Reproduce

Use Python 3.13. Extract the [v1.1 dataset](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) into a separate directory. Run from the repo root and substitute that directory below.

~~~sh
python -m pip install -r requirements.txt
python build.py ../data
python checks.py
python test_app.py
python -m streamlit run app.py
~~~

To serve the fast version locally, run python -m http.server 8000 and visit http://localhost:8000/. The checked-in cube allows either dashboard to run without raw records. No external AI service receives orders.

## Walkthrough

1. Trace one event through build.py. A Z timestamp becomes IST before classifying orders. The app clock is already local. Canonical cities come from stores. Deduplicate event IDs before removing the refund suffix.
2. Inspect [hourly](city_hour.csv) and [city by band](city_band.csv) economics. The amount columns through adjusted are per-order INR. Fixed is the allocated shift charge. Adjusted reduces the goods base by refunds. Total CM uses the original sheet. The calendar reconciliation includes all enabled shifts.
3. Read [answers.sql](answers.sql) against the in-memory SQLite tables in build.py. Raw contains the original ID and clock, orders contains cleaned delivery IDs, launch contains post-launch deliveries with economics, and assignment retains zero purchasers.
4. Check [experiment.csv](experiment.csv). Rows W1–W8 use the full assigned denominators. Late minus early compares each customer's last four weekly average with their first four. The fee test measures pricing under existing operations. Opening versus closure requires a separate test.
5. Review the report for cleaning counts, uncertainty, demand forecast, repeat behavior and AI limitations. The PDFs are fixed summaries of v1.1. To render again, install reportlab and run python report.py with Arial regular and bold available as arial.ttf and arialbd.ttf in the Windows Fonts folder or NIGHT_FONT_DIR. Narrative and headline numbers are tied to the v1.1 snapshot. The pipeline regenerates the tables and dashboard data.

The public files contain aggregate measurements and store codes only. The raw dataset remains outside this repository.
