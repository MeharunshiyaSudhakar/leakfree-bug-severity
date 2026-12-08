"""Download public bug reports from a Bugzilla REST API into the ordtriage CSV schema.

  python scripts/fetch_bugzilla.py --base https://bugs.eclipse.org/bugs \
      --products BIRT Mylyn PDE Papyrus TPTP --out data/eclipse_bugs.csv

Resumable (re-run continues), polite (rate limited, retries). Output columns:
report_id,title,description,severity,component,product,created_at
description = first comment of the bug. Check the site's terms of use / rate limits first.
NOTE: Eclipse Bugzilla (bugs.eclipse.org) has been shut down - use convert_msr2013.py instead.
NOTE: written against the documented Bugzilla 5 REST API; verify with --limit-per-product 50 first.
"""
from __future__ import annotations
import argparse, csv, json, sys, time, urllib.parse, urllib.request
from pathlib import Path

FIELDS = "id,summary,severity,component,product,creation_time"


def http_get(url: str, retries: int = 5, pause: float = 0.4) -> dict:
    for k in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ordtriage-research/0.1", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode("utf-8", "replace")
            try:
                data = json.loads(text)
            except ValueError:   # HTML page (site down / REST disabled): retrying will not help
                raise SystemExit(f"Server did not return JSON for {url}\nFirst 200 chars: {text[:200]!r}\n"
                                 "The site may be shut down (Eclipse Bugzilla is) or REST may be disabled.")
            time.sleep(pause)
            return data
        except SystemExit:
            raise
        except Exception as e:                      # network / 429 / 5xx
            wait = 2 ** k
            print(f"  retry {k+1}/{retries} after {wait}s: {e}", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError(f"giving up on {url}")


def list_bugs(base, product, limit, offset, get=http_get):
    q = urllib.parse.urlencode({"product": product, "include_fields": FIELDS, "limit": limit, "offset": offset})
    return get(f"{base}/rest/bug?{q}").get("bugs", [])


def first_comments(base, ids, get=http_get) -> dict[int, str]:
    """Return {bug_id: first comment text}. Batched; falls back to one request per bug."""
    out: dict[int, str] = {}
    q = "&".join(f"ids={i}" for i in ids)
    try:
        bugs = get(f"{base}/rest/bug/{ids[0]}/comment?{q}").get("bugs", {})
        for k, v in bugs.items():
            if v.get("comments"):
                out[int(k)] = v["comments"][0].get("text", "") or ""
    except Exception as e:
        print("  batch comment fetch failed, falling back:", e, file=sys.stderr)
    for i in ids:
        if i not in out:
            try:
                bugs = get(f"{base}/rest/bug/{i}/comment").get("bugs", {})
                c = bugs.get(str(i), {}).get("comments", [])
                out[i] = c[0].get("text", "") if c else ""
            except Exception as e:
                print(f"  bug {i}: {e}", file=sys.stderr)
    return out


def fetch_product(base, product, work: Path, page=500, batch=50, cap=0, get=http_get):
    lst = work / f"{product}_list.json"
    if lst.exists():
        bugs = json.loads(lst.read_text())
    else:
        bugs, off = [], 0
        while True:
            chunk = list_bugs(base, product, page, off, get)
            bugs += chunk; off += page
            print(f"{product}: listed {len(bugs)}", flush=True)
            if len(chunk) < page or (cap and len(bugs) >= cap):
                break
        bugs = bugs[:cap] if cap else bugs
        lst.write_text(json.dumps(bugs))
    cfile = work / f"{product}_comments.jsonl"
    done = set()
    if cfile.exists():
        done = {json.loads(l)["id"] for l in cfile.read_text().splitlines() if l.strip()}
    todo = [b["id"] for b in bugs if b["id"] not in done]
    with cfile.open("a", encoding="utf-8") as f:
        for i in range(0, len(todo), batch):
            ids = todo[i:i + batch]
            for bid, text in first_comments(base, ids, get).items():
                f.write(json.dumps({"id": bid, "text": text}) + "\n")
            print(f"{product}: comments {min(i + batch, len(todo))}/{len(todo)}", flush=True)
    texts = {}
    for l in cfile.read_text(encoding="utf-8").splitlines():
        if l.strip():
            j = json.loads(l); texts[j["id"]] = j["text"]
    return bugs, texts


def write_csv(rows, out: Path):
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["report_id", "title", "description", "severity", "component", "product", "created_at"])
        w.writeheader(); w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="e.g. https://bugs.eclipse.org/bugs or https://bugzilla.mozilla.org")
    ap.add_argument("--products", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit-per-product", type=int, default=0, help="0 = all; use 50 for a first test")
    a = ap.parse_args()
    out = Path(a.out); work = out.parent / (out.stem + "_work"); work.mkdir(parents=True, exist_ok=True)
    rows = []
    for p in a.products:
        bugs, texts = fetch_product(a.base.rstrip("/"), p, work, cap=a.limit_per_product)
        for b in bugs:
            rows.append({"report_id": f"{p}-{b['id']}", "title": b.get("summary", ""),
                         "description": texts.get(b["id"], ""), "severity": b.get("severity", ""),
                         "component": b.get("component", ""), "product": b.get("product", p),
                         "created_at": b.get("creation_time", "")})
    write_csv(rows, out)
    print(f"wrote {len(rows)} rows -> {out}")


if __name__ == "__main__":
    main()
