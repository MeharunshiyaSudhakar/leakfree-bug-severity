"""Fetch the description (comment 0) of Mozilla bugs from the public bugzilla.mozilla.org REST API.

  python scripts/fetch_bmo_descriptions.py --meta Bug_meta_data_230k_all.csv --out data/bmo_descriptions.csv

Bugs are taken from the BugsRepo metadata: type == defect and a severity that ordtriage maps (S1-S4 or legacy names).
Requests: GET /rest/bug/<first>/comment?ids=<id>&ids=<id>... in batches; a batch that errors (e.g. a bug that has since
become private) is split in half recursively, so one bad bug costs only a few extra requests. Polite pacing, retries,
and resumable: already-fetched ids in --out are skipped. Output columns: bug_id, creation_time, text (raw comment 0),
fetched_at. Public data, read without login (https://wiki.mozilla.org/BMO/REST)."""
from __future__ import annotations
import argparse, csv, json, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ordtriage.data import SEVERITY_MAP

API = "https://bugzilla.mozilla.org/rest/bug/{first}/comment?"
UA = "ordtriage-research/1.0 (academic study of bug severity prediction; public read-only)"


def get_json(url, retries=5, pause=1.0):
    for k in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:          # 4xx: do not retry (private bug etc.)
            if 400 <= e.code < 500 and e.code != 429:
                return {"error": True, "code": e.code}
            time.sleep(pause * (2 ** k))
        except Exception:
            time.sleep(pause * (2 ** k))
    return {"error": True, "code": "retries"}


def fetch_batch(ids, fetch=get_json):
    """Return {bug_id: comment0 dict}; bisect on error."""
    url = API.format(first=ids[0]) + urllib.parse.urlencode([("ids", i) for i in ids[1:]])
    js = fetch(url)
    if js.get("error") or "bugs" not in js:
        if len(ids) == 1:
            return {}
        h = len(ids) // 2
        out = fetch_batch(ids[:h], fetch); out.update(fetch_batch(ids[h:], fetch)); return out
    out = {}
    for bid, v in js["bugs"].items():
        cs = v.get("comments", [])
        c0 = [c for c in cs if c.get("count") == 0] or cs[:1]
        if c0:
            out[int(bid)] = c0[0]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--batch", type=int, default=50); ap.add_argument("--sleep", type=float, default=0.6)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    m = pd.read_csv(a.meta, usecols=["id", "severity", "type"], dtype=str, encoding_errors="replace")
    m = m.drop_duplicates("id")
    m = m[(m["type"].str.lower() == "defect") & (m["severity"].str.lower().str.strip().isin(SEVERITY_MAP))]
    ids = sorted({int(i) for i in m["id"] if str(i).isdigit()})
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    done = set(pd.read_csv(out, usecols=["bug_id"])["bug_id"].astype(int)) if out.exists() else set()
    todo = [i for i in ids if i not in done]
    if a.limit: todo = todo[:a.limit]
    print(f"labelled defects {len(ids):,}; already fetched {len(done):,}; to fetch {len(todo):,}", flush=True)
    new = not out.exists()
    t0, got = time.time(), 0
    with out.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["bug_id", "creation_time", "text", "fetched_at"])
        for s in range(0, len(todo), a.batch):
            res = fetch_batch(todo[s:s + a.batch])
            now = datetime.now(timezone.utc).isoformat(timespec="seconds")
            for bid, c in res.items():
                w.writerow([bid, c.get("creation_time", ""), c.get("text", ""), now]); got += 1
            f.flush()
            if (s // a.batch) % 50 == 0:
                print(f"{s + len(todo[s:s + a.batch]):,}/{len(todo):,} requested, {got:,} descriptions, {time.time() - t0:.0f}s", flush=True)
            time.sleep(a.sleep)
    print(f"done: {got:,} new descriptions in {time.time() - t0:.0f}s; missing {len(todo) - got:,}")


if __name__ == "__main__":
    main()
