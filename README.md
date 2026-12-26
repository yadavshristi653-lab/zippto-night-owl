# Zippto Night Owl: are late-night orders making or losing money?

**Losing.** Since launch (28 September 2026), Zippto lost ₹24.36 per night order, while a day order made ₹94.88.

- **Live dashboard:** https://zippto-night-owl863264812.streamlit.app/
- **Ask the data:** type a question at the bottom of the dashboard to get an answer with its SQL.
- **Report:** [Project report (PDF)](Zippto_Night_Owl_Project_Report.pdf)

## Key findings

| Finding | Result |
|---|---|
| Night store cost per order | ₹70.23 |
| Cities with a positive night margin | None |
| Smallest night loss per order | Bengaluru (₹4.69), Mumbai (₹12.34) |
| Night repeat rate | 85.72% |
| Free delivery | 0.13 more orders per user, ₹14.30 less margin per user |
| Night demand forecast | About 3,570 orders a week |

**Recommendation:** do not continue night delivery in its current form. Trial it in Bengaluru and Mumbai, scale down or pause it in Gurugram and Hyderabad, and do not roll out free delivery.

## What is in this repo

| File | Purpose |
|---|---|
| Notebook (`.ipynb`) | Cleaning, SQL queries, unit economics, experiment and forecast |
| `app.py` | Streamlit dashboard |
| `chat.py` | "Ask the data" chat using Gemini |
| `dashboard_data.csv.gz` | Data used by the dashboard |
| `requirements.txt` | Libraries for the dashboard |
| Report (`.pdf`) | Full findings, CFO memo and AI judgment |

## Tools

- **Python, pandas and DuckDB:** data cleaning and SQL queries
- **SciPy:** statistical tests for the experiment
- **statsmodels:** SARIMAX forecast
- **Power BI and Streamlit:** dashboards
- **Altair:** chart in the Streamlit app
- **Gemini API:** "Ask the data" chat

The raw data comes from the [competition dataset](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) and is not stored in this repo.
