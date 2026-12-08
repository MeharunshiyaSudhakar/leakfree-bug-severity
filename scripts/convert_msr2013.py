"""Download + convert the public MSR 2013 Eclipse & Mozilla Defect Tracking Dataset
(Lamkanfi et al., github.com/ansymo/msr2013-bug_dataset) into the ordtriage CSV schema.

  python scripts/convert_msr2013.py --download --out data/msr2013.csv

Products: Eclipse {Platform, JDT, CDT, PDE}, Mozilla {Core, Firefox, Thunderbird, Bugzilla}.
Only genuine defects (feature requests already removed by the authors).
LIMITATION: the dataset has the TITLE (short_desc) only - no description text. Say so in the paper.

Methodological choices (state them in the paper):
  text      = title as first recorded (report-time text; later edits are NOT used)
  severity  = --severity-policy last (default): final value after triage; 'first' = value at report time
  component = --component-policy last (default): final component after re-assignments = routing target
"""
from __future__ import annotations
import argparse, csv, sys, tarfile, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://raw.githubusercontent.com/ansymo/msr2013-bug_dataset/master/data/{}.tar.gz"
ECOSYSTEMS = ("eclipse", "mozilla")


def download(raw_dir: Path):
    raw_dir.mkdir(parents=True, exist_ok=True)
    for eco in ECOSYSTEMS:
        dest = raw_dir / f"{eco}.tar.gz"
        if not dest.exists():
            print("downloading", eco, flush=True)
            urllib.request.urlretrieve(BASE.format(eco), dest)
        if not (raw_dir / eco).exists():
            with tarfile.open(dest) as t:
                t.extractall(raw_dir)
    return raw_dir


def parse_attr(path: Path, policy: str) -> dict[str, str]:
    """{report_id: value}; policy first|last by update time. Streaming (big files)."""
    out = {}
    for _, el in ET.iterparse(path, events=("end",)):
        if el.tag == "report":
            ups = []
            for u in el.findall("update"):
                w, v = u.findtext("when"), u.findtext("what")
                if v is not None and w and w.strip().lstrip("-").isdigit():
                    ups.append((int(w), v.strip()))
            if ups:
                ups.sort(key=lambda x: x[0])
                out[el.get("id")] = (ups[0] if policy == "first" else ups[-1])[1]
            el.clear()
    return out


def parse_opening(path: Path) -> dict[str, int]:
    out = {}
    for _, el in ET.iterparse(path, events=("end",)):
        if el.tag == "report":
            t = el.findtext("opening_time")
            if t and t.strip().isdigit():
                out[el.get("id")] = int(t)
            el.clear()
    return out


def convert(root: Path, severity_policy="last", component_policy="last") -> list[dict]:
    rows = []
    for eco in ECOSYSTEMS:
        if not (root / eco).is_dir():
            print(f"no '{eco}' folder under {root} - skipping", file=sys.stderr); continue
        for pdir in sorted(p for p in (root / eco).iterdir() if p.is_dir()):
            need = ["severity.xml", "component.xml", "short_desc.xml", "reports.xml"]
            if not all((pdir / f).exists() for f in need):
                print("skip (missing files):", pdir, file=sys.stderr); continue
            sev = parse_attr(pdir / "severity.xml", severity_policy)
            comp = parse_attr(pdir / "component.xml", component_policy)
            title = parse_attr(pdir / "short_desc.xml", "first")
            opened = parse_opening(pdir / "reports.xml")
            n0 = len(rows)
            for rid, ts in opened.items():
                if rid in sev and rid in comp and rid in title:
                    rows.append({"report_id": f"{pdir.name}-{rid}", "title": title[rid], "description": "",
                                 "severity": sev[rid].lower(), "component": comp[rid], "product": pdir.name,
                                 "ecosystem": eco,
                                 "created_at": datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()})
            print(f"{eco}/{pdir.name}: {len(rows) - n0:,} reports", flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--download", action="store_true", help="fetch + extract the two tar.gz from GitHub")
    ap.add_argument("--root", help="folder that contains eclipse/ and mozilla/ (if already extracted)")
    ap.add_argument("--raw-dir", default="data/raw_msr2013")
    ap.add_argument("--severity-policy", choices=["first", "last"], default="last")
    ap.add_argument("--component-policy", choices=["first", "last"], default="last")
    a = ap.parse_args()
    root = Path(a.root) if a.root else download(Path(a.raw_dir)) if a.download else None
    if root is None:
        sys.exit("give --download or --root")
    rows = convert(root, a.severity_policy, a.component_policy)
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["report_id", "title", "description", "severity", "component", "product", "ecosystem", "created_at"])
        w.writeheader(); w.writerows(rows)
    print(f"wrote {len(rows):,} rows -> {out}")


if __name__ == "__main__":
    main()
