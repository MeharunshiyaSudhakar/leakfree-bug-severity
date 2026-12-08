import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import fetch_bugzilla as F
from ordtriage import data as D


def make_fake(n=130, batch_ok=True):
    bugs = [{"id": i, "summary": f"crash in editor module {i}", "severity": ["minor", "normal", "major"][i % 3],
             "component": ["UI", "Core"][i % 2], "product": "PDE", "creation_time": f"2016-01-{(i % 28) + 1:02d}T10:00:00Z"}
            for i in range(1, n + 1)]
    def get(url):
        if "/rest/bug?" in url:
            from urllib.parse import urlparse, parse_qs
            q = parse_qs(urlparse(url).query); off, lim = int(q["offset"][0]), int(q["limit"][0])
            return {"bugs": bugs[off:off + lim]}
        if "/comment" in url:
            ids = [int(x.split("=")[1]) for x in url.split("?")[1].split("&")] if "?" in url else [int(url.split("/bug/")[1].split("/")[0])]
            if not batch_ok and len(ids) > 1:
                raise RuntimeError("batch unsupported")
            return {"bugs": {str(i): {"comments": [{"text": f"steps to reproduce number {i}: the editor crashes with exception"}]} for i in ids}}
    return bugs, get


def test_fetch_paginates_batches_and_resumes(tmp_path):
    bugs, get = make_fake()
    b, t = F.fetch_product("http://x", "PDE", tmp_path, page=50, batch=20, get=get)
    assert len(b) == 130 and len(t) == 130
    calls = []
    def counting(url): calls.append(url); return get(url)
    F.fetch_product("http://x", "PDE", tmp_path, page=50, batch=20, get=counting)
    assert calls == []                                   # fully resumed from disk, no network


def test_batch_fallback_to_single(tmp_path):
    _, get = make_fake(30, batch_ok=False)
    b, t = F.fetch_product("http://x", "PDE", tmp_path, page=50, batch=10, get=get)
    assert len(t) == 30


def test_csv_feeds_module1(tmp_path):
    _, get = make_fake(200)
    bugs, texts = F.fetch_product("http://x", "PDE", tmp_path, page=100, batch=50, get=get)
    rows = [{"report_id": f"PDE-{b['id']}", "title": b["summary"], "description": texts[b["id"]], "severity": b["severity"],
             "component": b["component"], "product": b["product"], "created_at": b["creation_time"]} for b in bugs]
    out = tmp_path / "o.csv"; F.write_csv(rows, out)
    df, rep = D.prepare(D.load_table(out))
    assert rep["rows_out"] > 0 and set(df["severity"]) <= {0, 1, 2}
