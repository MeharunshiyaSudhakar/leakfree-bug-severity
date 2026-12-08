import subprocess, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_convert_bugsrepo(tmp_path):
    pd.DataFrame({"id": [1, 2, 3, 4], "severity": ["S1", "S3", "S4", "enhancement"],
                  "summary": ["crash on start of app now", "button misaligned in dialog", "typo in menu label text", "add dark mode"],
                  "product": ["Core"] * 4, "component": ["A", "B", "A", "C"],
                  "creation_time": ["2020-01-01T00:00:00Z"] * 4, "type": ["defect", "defect", "defect", "enhancement"]}
                 ).to_csv(tmp_path / "m.csv", index=False)
    pd.DataFrame({"bug_id": [1, 1, 2, 3], "creation_time": ["2020-01-02T00:00:00Z", "2020-01-01T00:00:00Z"] + ["2020-01-01T00:00:00Z"] * 2,
                  "text": ["LATER comment", "first comment is description", "d2", "d3"]}).to_csv(tmp_path / "t.csv", index=False)
    out = tmp_path / "o.csv"
    subprocess.run([sys.executable, str(ROOT / "scripts/convert_bugsrepo.py"), "--meta", str(tmp_path / "m.csv"),
                    "--text", str(tmp_path / "t.csv"), "--out", str(out)], check=True, cwd=ROOT, capture_output=True)
    d = pd.read_csv(out)
    assert len(d) == 3                                              # enhancement-type dropped
    assert d.loc[d.report_id == 1, "description"].iloc[0] == "first comment is description"   # earliest = comment 0


def test_s_scale_mapped():
    sys.path.insert(0, str(ROOT))
    from ordtriage.data import SEVERITY_MAP
    assert [SEVERITY_MAP[k] for k in ("s1", "s2", "s3", "s4")] == [2, 2, 1, 0]
