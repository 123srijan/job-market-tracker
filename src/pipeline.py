"""Small, idempotent CSV-to-SQLite pipeline for the job tracker."""
from __future__ import annotations

import sqlite3
from pathlib import Path
import pandas as pd

REQUIRED = {"job_id", "title", "company", "location", "work_mode", "employment_type", "salary_min", "salary_max", "currency", "posted_date", "source_url", "description", "skills"}

def load_jobs(csv_path: str | Path, db_path: str | Path) -> int:
    jobs = pd.read_csv(csv_path).fillna("")
    missing = REQUIRED - set(jobs.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    if jobs.job_id.astype(str).duplicated().any():
        raise ValueError("job_id must be unique within each input file")
    for col in ("salary_min", "salary_max"):
        jobs[col] = pd.to_numeric(jobs[col].replace("", pd.NA), errors="coerce")
    jobs["posted_date"] = pd.to_datetime(jobs["posted_date"], errors="coerce").dt.strftime("%Y-%m-%d").fillna("")
    jobs["skills"] = jobs["skills"].astype(str).map(lambda s: "|".join(dict.fromkeys(x.strip() for x in s.split("|") if x.strip())))
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS dim_job (
          job_id TEXT PRIMARY KEY, title TEXT NOT NULL, company TEXT NOT NULL,
          location TEXT, work_mode TEXT, employment_type TEXT, salary_min REAL,
          salary_max REAL, currency TEXT, posted_date TEXT, source_url TEXT, description TEXT)""")
        con.execute("CREATE TABLE IF NOT EXISTS bridge_job_skill (job_id TEXT NOT NULL, skill TEXT NOT NULL, PRIMARY KEY(job_id, skill), FOREIGN KEY(job_id) REFERENCES dim_job(job_id))")
        rows = jobs.drop(columns="skills").where(pd.notna(jobs.drop(columns="skills")), None).to_dict("records")
        con.executemany("""INSERT INTO dim_job VALUES (:job_id,:title,:company,:location,:work_mode,:employment_type,:salary_min,:salary_max,:currency,:posted_date,:source_url,:description)
          ON CONFLICT(job_id) DO UPDATE SET title=excluded.title, company=excluded.company, location=excluded.location,
          work_mode=excluded.work_mode, employment_type=excluded.employment_type, salary_min=excluded.salary_min,
          salary_max=excluded.salary_max, currency=excluded.currency, posted_date=excluded.posted_date,
          source_url=excluded.source_url, description=excluded.description""", rows)
        for row in jobs[["job_id", "skills"]].itertuples(index=False):
            con.execute("DELETE FROM bridge_job_skill WHERE job_id=?", (row.job_id,))
            con.executemany("INSERT OR IGNORE INTO bridge_job_skill VALUES (?,?)", [(row.job_id, s.strip()) for s in row.skills.split("|") if s.strip()])
    return len(jobs)

def read_jobs(db_path: str | Path) -> pd.DataFrame:
    with sqlite3.connect(db_path) as con:
        return pd.read_sql_query("SELECT * FROM dim_job", con)

def read_skills(db_path: str | Path) -> pd.DataFrame:
    with sqlite3.connect(db_path) as con:
        return pd.read_sql_query("SELECT * FROM bridge_job_skill", con)
