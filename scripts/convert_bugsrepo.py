"""Convert BugsRepo (Mozilla Bugzilla, Zenodo 15004067; Ginde lab, EASE 2025) into the ordtriage CSV schema.

  python scripts/convert_bugsrepo.py --meta Bug_meta_data_230k_all.csv --text CSV_100k_filtered_bug_reports.csv \
         --out data/bugsrepo.csv

Inputs
  --meta : bug metadata (one row per bug): id, severity, summary, product, component, creation_time, type, status, resolution
  --text : comment/report text (may have several rows per bug): bug_id, creation_time, text. The EARLIEST row of each
           bug is taken as the report description (in Bugzilla, comment 0 is the description).
  --text-col : column holding the text (default 'text'; try 'Bug report' if that is the full report).
Only type == defect bugs are kept (when the column exists). Severity S1-S4 or legacy names are mapped in ordtriage.data.
Everything the script drops is counted and printed - put those counts in the paper.
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import pandas as pd

META_WANT = ["id", "severity", "summary", "product", "component", "creation_time", "type", "status", "resolution", "priority"]


def read_meta(path: str) -> pd.DataFrame:
    head = pd.read_csv(path, nrows=0).columns
    use = [c for c in META_WANT if c in head]
    miss = [c for c in ("id", "severity", "summary", "product", "component", "creation_time") if c not in use]
    if miss:
        sys.exit(f"meta file lacks required columns {miss}; it has {list(head)[:30]} ...")
    return pd.read_csv(path, usecols=use, dtype=str, low_memory=False, encoding_errors="replace")


def read_text(path: str, text_col: str, id_col: str, time_col: str, max_chars: int) -> pd.DataFrame:
    parts = []
    for ch in pd.read_csv(path, usecols=[id_col, time_col, text_col], dtype=str, chunksize=200_000, low_memory=False,
                           encoding_errors="replace"):
        ch = ch.dropna(subset=[id_col]).copy()
        ch[time_col] = pd.to_datetime(ch[time_col], errors="coerce", utc=True)
        ch = ch.sort_values(time_col).drop_duplicates(id_col, keep="first")   # earliest row per bug in this chunk
        parts.append(ch)
    t = pd.concat(parts).sort_values(time_col).drop_duplicates(id_col, keep="first")
    t["description"] = t[text_col].fillna("").astype(str).str.slice(0, max_chars)
    return t[[id_col, "description"]].rename(columns={id_col: "id"})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", required=True); ap.add_argument("--text", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--text-col", default="text"); ap.add_argument("--text-id-col", default="bug_id")
    ap.add_argument("--text-time-col", default="creation_time"); ap.add_argument("--max-chars", type=int, default=2000)
    a = ap.parse_args()

    m = read_meta(a.meta)
    rep = {"meta_rows": len(m)}
    m = m.drop_duplicates("id")
    rep["meta_unique_ids"] = len(m)
    if "type" in m:
        print("type values:", m["type"].str.lower().value_counts().head(6).to_dict())
        m = m[m["type"].str.lower() == "defect"]
    rep["after_defect_filter"] = len(m)
    print("severity values (defects):", m["severity"].str.lower().value_counts(dropna=False).head(12).to_dict())

    t = read_text(a.text, a.text_col, a.text_id_col, a.text_time_col, a.max_chars)
    rep["text_bugs"] = len(t)
    d = m.merge(t, on="id", how="inner")
    rep["after_join_with_text"] = len(d)
    d = d.rename(columns={"id": "report_id", "summary": "title", "creation_time": "created_at"})
    d["ecosystem"] = "mozilla"
    out = d[["report_id", "title", "description", "severity", "component", "product", "ecosystem", "created_at"]]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(a.out, index=False)
    L = out["description"].str.len()
    print("report:", rep)
    print(f"description chars: median {L.median():.0f}, share empty {(L == 0).mean():.1%}")
    print("created_at range:", out["created_at"].min(), "->", out["created_at"].max())
    print(f"wrote {len(out):,} rows -> {a.out}")


if __name__ == "__main__":
    main()
