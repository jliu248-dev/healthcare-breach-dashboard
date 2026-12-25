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




# healthcare dashboard insights
the project was used to take the 8000+ reported US healthcare breaches , say demographic of who gets hit, how they get hit and how badly they get hit, with a test of whether AI can read the breach summary and name what happened. 

![Dashboard](docs/dashboard.png)

# key findings for 2026 
1. Hacking caused 6% of breach reports in 2011 and 85% in 2026. People affected rose from 19 million to 110 million over the same years.
2. in 2026 3262 reports involved a network service compared to 1399 only involved email 
3. 1260 business associates were involved out of 8186 total breaches so 15% of breaches involved business associates 
4. the 10 biggest breaches affect 38% of total people affected 

# So what?
Comparing the early years of the HHS list (2009–2011) to today shows a major shift: breaches used to come mostly from physical theft, like stolen laptops and paper records, and now they come mostly from hacking into network servers and email. Since hacked servers and email also cause most of the damage, this points to gaps in email security, data loss prevention and vendor risk tools, the systems meant to keep patient data safe.

## Data
- source: HHS office for civil rights breach list(breaches affecting 500+ people) via datahub.io built from HHS own CSV report 
- downloaded 8189 reports 6685 so 81.6% reports with a written summary 
- i spot checked 10 rows against the HHS site:[HHS Office for Civil Rights breach portal ](https://ocrportal.hhs.gov/ocr/breach/breach_frontpage.jsf?faces-redirect=true)


## the AI Checker 
- Method: Used Claude Opus 5.5 as the model which read hhs written summary and picked out one of HHS's 6 breach types 
- Sample: 284 single-type reports, up to 50 per type (random_state=42). Claude has been scored on the first 48 so far.
- Compared against a single keyword rule 

 | Method        | Accuracy | Macro F1 (avg grade across types) |
|---------------|----------|----------|
| Claude        | 95.8%    | 0.62     |
| Keyword rules | 75.0%    | 0.45     |

- when handgrading claude only got 2 of the 49 reports wrong. I read both summaries myself and in both cases the summary was too vague to tell which label was right, so claude wasn't at fault but rather the description was so it stays at 95.8%
- labeling 40 reports cost around $0.25 in API fees. The exact prompt with rules and models are in src/ai_label.py

## limits and what to improve
- years are only in when a breach was reported and it isn't necessarily when it happened 
- it only analyzes breaches affecting 509+ people on that list
- Breach types are chosen by the organization that reports, so some of them are wrong/unclear and also we need to factor in human error
- summaries exsist for most cases, so the ai can lean towards older reports 
- A few giant breaches make up a big chunk of the "people affected" total (the 10 biggest are 38% of it), so that number says more about those few cases than about a typical breach.


# how to launch the website 
## How to run it

**See it live:**(https://healthcare-breach-dashboard-imwkzzftg2kifvhqzrxkh5.streamlit.app/)

**Run the dashboard on your own computer** (no database or API key needed):

```
git clone https://github.com/jliu248-dev/healthcare-breach-dashboard.git
cd healthcare-breach-dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app/dashboard.py
```

**Rebuild everything from scratch** (needs MySQL and an Anthropic API key in a `.env` file):

1. Download `breaches.csv` from the datahub.io copy of the HHS list into `data/raw/`.
2. Clean it and load it into MySQL: `python src/clean_data.py`, then `python src/load_mysql.py`
3. Run the AI test: `python src/make_sample.py`, then `python src/ai_label.py`, then `python src/evaluate.py`
4. Export the dashboard data: `python src/export_for_dashboard.py`

