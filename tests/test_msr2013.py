import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import convert_msr2013 as C
from ordtriage import data as D
import pandas as pd


def _w(p, tag, body):
    p.write_text(f'<?xml version="1.0"?>\n<{tag}>{body}</{tag}>')


def _upd(rid, items):
    return f'<report id="{rid}">' + "".join(f"<update><when>{w}</when><what>{v}</what></update>" for w, v in items) + "</report>"


def make(tmp):
    d = tmp / "eclipse" / "PDE"; d.mkdir(parents=True)
    _w(d / "severity.xml", "severity", _upd(1, [(100, "normal"), (200, "critical")]) + _upd(2, [(300, "minor"), (250, "normal")]))
    _w(d / "component.xml", "component", _upd(1, [(100, "UI"), (150, "Core")]) + _upd(2, [(100, "UI")]))
    _w(d / "short_desc.xml", "short_desc", _upd(1, [(100, "editor crashes on save "), (120, "edited title")]) + _upd(2, [(100, "typo in label")]))
    _w(d / "reports.xml", "reports", '<report id="1"><opening_time>1172569998</opening_time></report><report id="2"><opening_time>1180539240</opening_time></report><report id="3"><opening_time>1</opening_time></report>')
    return tmp


def test_policies_and_ordering(tmp_path):
    root = make(tmp_path)
    last = {r["report_id"]: r for r in C.convert(root, "last", "last")}
    first = {r["report_id"]: r for r in C.convert(root, "first", "first")}
    assert last["PDE-1"]["severity"] == "critical" and first["PDE-1"]["severity"] == "normal"
    assert last["PDE-2"]["severity"] == "minor"          # sorted by time, not file order: 300 is last
    assert first["PDE-2"]["severity"] == "normal"        # 250 earlier than 300
    assert last["PDE-1"]["component"] == "Core" and first["PDE-1"]["component"] == "UI"
    assert last["PDE-1"]["title"] == "editor crashes on save"   # first title, stripped (no later edits)
    assert "PDE-3" not in last                           # report missing labels is skipped


def test_output_feeds_module1(tmp_path):
    rows = C.convert(make(tmp_path))
    df = pd.DataFrame(rows)
    clean, rep = D.prepare(df)
    assert set(clean["project"]) == {"PDE"} and rep["rows_out"] == 2
