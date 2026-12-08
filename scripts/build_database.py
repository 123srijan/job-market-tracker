import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.pipeline import load_jobs

parser = argparse.ArgumentParser(description="Validate and load job listings into SQLite")
parser.add_argument("--input", default=str(ROOT / "data" / "jobs.csv"))
parser.add_argument("--db", default=str(ROOT / "data" / "jobs.sqlite"))
args = parser.parse_args()
count = load_jobs(args.input, args.db)
print(f"Loaded or updated {count} listings into {args.db}")
