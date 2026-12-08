"""Inspect any csv/parquet BEFORE running Module 1: shows columns and which ones we detect.
  python scripts/inspect_data.py data/eclipse_bugs.csv"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ordtriage import data as D

df = D.load_table(sys.argv[1])
print(f"rows: {len(df):,}\ncolumns: {list(df.columns)}\n")
print(df.dtypes.to_string(), "\n")
for what, cands in [("severity", ["severity", "severity_raw", "bug_severity"]), ("component", ["component"]),
                    ("project", ["product", "project", "source"]), ("time", ["created_at", "creation_time", "time", "date"]),
                    ("id", ["report_id", "id", "bug_id"])]:
    hit = D._pick(df, None, cands, what)
    print(f"{what:10s} -> {hit if hit else 'NOT FOUND: pass --' + what + '-col NAME'}")
sev = D._pick(df, None, ["severity", "severity_raw", "bug_severity"], "severity")
if sev:
    print("\nseverity values:\n", df[sev].astype(str).str.lower().value_counts().head(15).to_string())
    print("\n(only trivial/minor/normal/major/critical/blocker are used; others, e.g. enhancement, are dropped)")
proj = D._pick(df, None, ["product", "project", "source"], "project")
if proj:
    print("\nprojects:\n", df[proj].value_counts().head(15).to_string())
