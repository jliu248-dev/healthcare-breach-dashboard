# Healthcare Breach Dashboard

**[Open the live dashboard](https://healthcare-breach-dashboard-imwkzzftg2kifvhqzrxkh5.streamlit.app/)**

What 8,186 reported US healthcare data breaches show about who gets hit, how, and how badly, plus a test of whether AI can read a breach summary and name what happened.

<img alt="dashboard" src="https://github.com/user-attachments/assets/a2d2a63e-9391-4691-a86d-3ff4deb7c724" />

## Key findings
1. Hacking caused 6% of breach reports in 2011 and 85% in 2026. People affected rose from 19 million to 110 million over the same years.
2. Of all hacking reports, 3,262 involved a network server and 1,399 involved email.
3. A business associate (vendor) was involved in 1,260 of 8,186 reports, about 15%.
4. The 10 biggest breaches account for 38% of all people affected.

## So what?
Comparing the early years of the HHS list (2009–2011) to today shows a major shift: breaches used to come mostly from physical theft, like stolen laptops and paper records, and now they come mostly from hacking into network servers and email. Since hacked servers and email also cause most of the damage, this points to gaps in email security, data loss prevention and vendor risk tools, the systems meant to keep patient data safe.

## Data
- Source: HHS Office for Civil Rights breach list (breaches affecting 500+ people), via the datahub.io copy built from HHS's own CSV export.
- 8,186 reports after cleaning; 81.6% have a written summary.

## The AI check
- Method: Claude Opus 5.5 read only HHS's written summary and picked one of HHS's 6 breach types.
- Sample: 284 single-type reports, up to 50 per type (random_state=42). Claude has been scored on the first 48 so far.
- Compared against a simple keyword rule.

| Method        | Accuracy | Macro F1 (avg grade across types) |
|---------------|----------|-----------------------------------|
| Claude        | 95.8%    | 0.62                              |
| Keyword rules | 75.0%    | 0.45                              |

- Claude got 2 of the 48 reports wrong. I read both summaries myself, and in both cases the summary was too vague to tell which label was right, so accuracy stays at 95.8%.
- Macro F1 is lower than accuracy because this first batch has no Improper Disposal or Other reports. Scoring the full sample of 284 is the next step.
- Labeling the 48 reports cost about $0.25 in API fees. The exact prompt, rules and model are in `src/ai_label.py`.

## Limits
- Years are when a breach was reported, not when it happened.
- Only breaches affecting 500+ people are on the list.
- Breach types are chosen by the organization that reports, so some are wrong or unclear.
- Summaries exist mostly for closed cases, so the AI test leans toward older reports.
- A few giant breaches make up a big chunk of the "people affected" total (the 10 biggest are 38% of it), so that number says more about those few cases than about a typical breach.

## How to run it

**See it live:** [healthcare breach dashboard](https://healthcare-breach-dashboard-imwkzzftg2kifvhqzrxkh5.streamlit.app/)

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

## Tools
Python (pandas), MySQL, SQLAlchemy, Streamlit, Plotly, scikit-learn, the Anthropic API.

