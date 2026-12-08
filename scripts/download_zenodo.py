"""List / download the files of a Zenodo record (public datasets).
  python scripts/download_zenodo.py --record 14229936 --list
  python scripts/download_zenodo.py --record 14229936 --out data/zenodo_eclipse
(record id = the number at the end of the DOI 10.5281/zenodo.<id>)"""
import argparse, json, sys, urllib.request
from pathlib import Path


def get_files(record: str):
    req = urllib.request.Request(f"https://zenodo.org/api/records/{record}", headers={"User-Agent": "ordtriage-research/0.1"})
    meta = json.loads(urllib.request.urlopen(req, timeout=60).read().decode())
    files = meta.get("files", [])
    if isinstance(files, dict):                       # newer API shape
        files = files.get("entries", [])
        files = list(files.values()) if isinstance(files, dict) else files
    out = []
    for f in files:
        name = f.get("key") or f.get("filename")
        link = (f.get("links") or {}).get("self") or (f.get("links") or {}).get("content")
        out.append((name, f.get("size", 0), link))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", required=True); ap.add_argument("--out", default="data/zenodo")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    files = get_files(a.record)
    for n, s, _ in files:
        print(f"{n}\t{s/1e6:.1f} MB")
    if a.list:
        return
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for n, s, link in files:
        dest = out / n
        if dest.exists() and dest.stat().st_size == s:
            print("skip", n); continue
        print("downloading", n, flush=True)
        urllib.request.urlretrieve(link, dest)
    print("done ->", out)


if __name__ == "__main__":
    main()
