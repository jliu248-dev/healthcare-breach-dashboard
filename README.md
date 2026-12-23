# Healthcare Breach Dashboard

**Status: in progress (winter 2026–27).** Results and the dashboard will be added when the analysis is finished.

## Goal

Hospitals and clinics must report data breaches that affect 500 or more patients to the U.S. Department of Health and Human Services (HHS). This project uses that public list to answer two questions:

1. What kinds of breaches happen most, and to which kinds of organizations?
2. Can an AI model correctly tell what type of breach happened from the written summary alone? I test this by comparing Claude's label against the official HHS label, and against a simple keyword rule as a baseline.

## How it works (so far)

| Step | File | What it does |
| --- | --- | --- |
| 1 | `src/first_look.py` | Loads the raw HHS export and checks its shape and missing summaries |
| 2 | `src/clean_data.py` | Cleans dates, types and columns into one tidy table |
| 3 | `src/load_mysql.py` | Loads the clean table into MySQL |
| 4 | `sql/questions.sql` | SQL queries for the main business questions |
| 5 | `src/make_sample.py` | Picks a sample with up to 50 reports per breach type |
| 6 | `src/ai_label.py` | Asks Claude to label each sampled report, saved to `data/ai/` |

Still to do: score Claude's labels against HHS, review the misses by hand, build the dashboard, and write up findings.

## Tools

Python (pandas), MySQL, SQLAlchemy, the Anthropic API.

## Data

The HHS Office for Civil Rights breach report list (breaches of 500+ patients, U.S. only). Raw and cleaned data files are not committed; see `src/first_look.py` for the expected input path.

## Run it

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# put ANTHROPIC_API_KEY and your MySQL settings in a .env file (never commit it)
```
