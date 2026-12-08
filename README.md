# Job Market Tracker

A portfolio project for exploring data roles, in-demand skills, and salary ranges. It includes a Streamlit dashboard, a reproducible sample dataset, a SQLite-backed ingestion pipeline, and SQL queries.

> The bundled listings are **synthetic demo data**, not live job postings. The app labels them accordingly. You can replace them with a permitted source using the CSV/API ingestion interface.

## Quick start

```bash
python -m venv .venv
.venv\Scripts\python.exe -m pip install --timeout 120 --retries 5 -r requirements.txt
.venv\Scripts\python.exe scripts\build_database.py
.venv\Scripts\python.exe -m streamlit run app.py
# macOS/Linux: source .venv/bin/activate, then use python -m pip and python -m streamlit
```

## What it demonstrates

- **Analytics:** KPI cards, salary and skill comparisons, filters, and trend views.
- **Data science:** a baseline salary estimator with transparent feature effects (optional extension documented below).
- **Data engineering:** validation, normalization, idempotent loading into SQLite, and a star-schema style model.
- **SQL:** reusable queries in `sql/` for role, skill, and location analysis.

## Project structure

```text
app.py                 Streamlit dashboard
data/jobs.csv          Synthetic source data
src/pipeline.py        Validation and SQLite loading
scripts/build_database.py  CLI pipeline entry point
sql/                   Analysis queries
```

## Data model

`dim_job` contains one row per listing. `bridge_job_skill` contains one row per job-skill pair. Loading uses `job_id` as a stable key, so rerunning the pipeline updates existing records rather than duplicating them.

## Refresh with your own data

Prepare a CSV with columns `job_id,title,company,location,work_mode,employment_type,salary_min,salary_max,currency,posted_date,source_url,description,skills`. Separate multiple skills with `|`. Use data you have permission to collect, respect source terms and rate limits, and avoid storing personal information. Then run:

```bash
python scripts/build_database.py --input path/to/jobs.csv --db data/jobs.sqlite
```

## Next portfolio upgrades

1. Add a scheduled API pull from a source that explicitly allows it.
2. Add dbt models and automated data quality checks.
3. Train a salary model and compare it with a median baseline using a time-based holdout.
4. Deploy the dashboard and document source coverage and limitations.

## License

MIT. See `LICENSE`.
